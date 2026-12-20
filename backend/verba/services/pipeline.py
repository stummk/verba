"""LLM post-processing pipeline: cleanup and translation of transcripts.

Both steps are optional and skipped entirely when no LLM is configured.
Results are stored per file in the derived_texts table and mirrored into the
workspace (transcripts/<stem>.<kind>.md) for user transparency.

Chunking follows segment boundaries with a small overlap so local models with
limited context windows never see a segment cut in half. What a chunk cannot
know is the recording it belongs to, and that matters in two different ways
(`overview.py` supplies both from one bounded reading of the whole text):

- A step that reproduces its material — cleanup, translation — stays
  chunk-local, because every sentence has to come back. It only takes the
  overview as orientation, so names, terms and spellings stay the same across
  chunk boundaries.
- A transcript type that turns its material into something else
  (`project_types.condense` on: minutes, a summary) must not run per chunk at
  all — the same instruction would produce one document per chunk, four
  titles for a file that was split into four. Its instruction runs once, over
  the digests of the whole recording.

Which of the two a type is has nothing to do with what its PDF export may do
(`project_types.verbatim`): a recording rewritten into minutes can still be
exported word for word.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from .. import db
from ..core.jobs import JobCancelled, job_queue, report_step, split_range
from ..events import hub
from . import chunking, learning, llm, overview, project_types, transcripts, workspace
from .languages import language_name

logger = logging.getLogger(__name__)

CLEANUP_SYSTEM_PROMPT = (
    "You clean up automatic transcriptions. Correct spelling, punctuation, and obvious "
    "mishearings; remove filler words and false starts. Do not change the meaning or "
    "wording beyond that, and do not omit anything. Reply only with the cleaned text, "
    "without commentary."
)

# What every translation owes, whatever it is a translation of. How it is to
# *sound* is no longer here: that is the transcript type's `translate_prompt`,
# because a song and a set of minutes want different answers inside the same
# installation, and until now nobody could say so
# (`project_types.DEFAULT_TRANSLATE_PROMPT` holds what this used to state).
TRANSLATE_SYSTEM_PROMPT = (
    "You translate transcriptions accurately and completely into {language}. Preserve the "
    "paragraphs and structure of the original. Reply only with the translation, without "
    "commentary."
)

# both steps hang the type's own prompt off the same heading
TYPE_CONTEXT_HEADING = "\n\nKontext zum Transkript:\n"


# ── derived texts ─────────────────────────────────────────────────────


def list_texts(file_id: int) -> list[dict[str, Any]]:
    with db.get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM derived_texts WHERE file_id = ? ORDER BY kind, language",
            (file_id,),
        ).fetchall()
    return db.rows_to_dicts(rows)


def get_text(file_id: int, kind: str, language: str = "") -> dict[str, Any] | None:
    with db.get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM derived_texts WHERE file_id = ? AND kind = ? AND language = ?",
            (file_id, kind, language),
        ).fetchone()
    return db.row_to_dict(row)


def save_text(
    file_id: int,
    kind: str,
    content: str,
    language: str = "",
    model: str = "",
    rules_used: list[int] | None = None,
) -> None:
    """Store what the model produced, replacing whatever was there.

    A fresh run starts over in every sense: the correction markers go with it.
    Keeping them would pair the new text with a version some earlier model
    wrote of a text that no longer exists — a delta between two strangers.
    `rules_used` are the learned rules this run was given, written down so a
    later correction knows what to count against (services/learning.py).

    `model` is the project's override, which is usually empty — the run then
    went to whatever the settings point at, and that is what belongs in the
    row. Asking afterwards is right here: the call has happened, so a local
    server has long since named the file it loaded.
    """
    model = model or llm.configured_model()
    used = ",".join(str(rule_id) for rule_id in rules_used or [])
    with db.get_conn() as conn:
        conn.execute(
            "INSERT INTO derived_texts (file_id, kind, language, content, model, rules_used) "
            "VALUES (?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(file_id, kind, language) DO UPDATE SET "
            "content = excluded.content, model = excluded.model, "
            "rules_used = excluded.rules_used, "
            "model_content = '', edited_at = '', "
            "created_at = datetime('now')",
            (file_id, kind, language, content, model, used),
        )
    _write_workspace_copy(file_id, kind, language, content)
    _publish_change(file_id, kind, language)


def delete_text(file_id: int, kind: str, language: str = "") -> bool:
    """Drop a derived text for good — the row and its workspace copy."""
    with db.get_conn() as conn:
        cursor = conn.execute(
            "DELETE FROM derived_texts WHERE file_id = ? AND kind = ? AND language = ?",
            (file_id, kind, language),
        )
        if cursor.rowcount == 0:
            return False
    _remove_workspace_copy(file_id, kind, language)
    _publish_change(file_id, kind, language)
    return True


def _publish_change(file_id: int, kind: str, language: str, origin: str = "model") -> None:
    # The search indexes the derived texts alongside the transcript, so every
    # write here is a change to what is findable — a name the cleanup corrected
    # is only searchable once this ran. Imported late: the vectorstore builds
    # its chunks from this module.
    from .vectorstore import maybe_enqueue_index

    maybe_enqueue_index(file_id)

    # The kinds travel with the event: an emptied or deleted text has to take
    # the "cleaned"/"translated" chip off the file row, and the receiver cannot
    # tell from one language alone whether the kind is gone for the whole file.
    #
    # So does the origin: an edit typed into an editor comes back to it, and
    # that editor holds the text already — it wrote it. "user" is what lets
    # it skip fetching the file's texts just to read its own back, which
    # while someone types would be one fetch per pause. It names the kind of
    # write, not who made it, so an editor pairs it with its own record of
    # what it sent: somebody else's edit arrives as "user" too, and that one
    # has to be fetched. Everything else — a finished step, a deleted text —
    # is "model" and is fetched in any case.
    hub.publish(
        "texts.changed",
        {
            "file_id": file_id,
            "kind": kind,
            "language": language,
            "kinds": present_kinds(file_id),
            "origin": origin,
        },
        file_id=file_id,
    )


def present_kinds(file_id: int) -> str:
    """The file's non-empty derived kinds, comma separated as in FILE_SELECT."""
    with db.get_conn() as conn:
        rows = conn.execute(
            "SELECT DISTINCT kind FROM derived_texts "
            "WHERE file_id = ? AND trim(content) != '' ORDER BY kind",
            (file_id,),
        ).fetchall()
    return ",".join(row["kind"] for row in rows)


def update_text_content(
    file_id: int, kind: str, language: str, content: str
) -> dict[str, Any] | None:
    """User edit of an existing derived text (keeps the model attribution).

    The first such edit puts the model's own version aside. SQLite evaluates
    every SET expression against the row as it was, so `content` on the right
    is still the old text — one statement does the freeze, and `edited_at`
    keeps a second edit from overwriting the model's version with the user's
    own earlier one.
    """
    before = get_text(file_id, kind, language)
    if before is None:
        return None
    with db.get_conn() as conn:
        cursor = conn.execute(
            "UPDATE derived_texts SET content = ?, "
            "model_content = CASE WHEN edited_at = '' THEN content ELSE model_content END, "
            "edited_at = datetime('now') "
            "WHERE file_id = ? AND kind = ? AND language = ?",
            (content, file_id, kind, language),
        )
        if cursor.rowcount == 0:
            return None
    _write_workspace_copy(file_id, kind, language, content)
    _publish_change(file_id, kind, language, origin="user")
    _learn_the_spellings(file_id, kind, language, before["content"], content)
    _count_against_the_rules(file_id, kind, language)
    _maybe_learn_rules(file_id, kind)
    return get_text(file_id, kind, language)


def _learn_the_spellings(file_id: int, kind: str, language: str, before: str, after: str) -> None:
    """What this correction says about the spelling of single words.

    Only the processed text teaches: a segment is where somebody retypes what
    they think they heard, this is where they read carefully and fix a name
    (services/learning.py). The language is the one the corrected text is in —
    for a translation that is the target language, not the recording's.

    Its own failure never reaches the edit: the text is saved either way, and
    a word that could not be remembered is worth a log line, not a lost
    correction.
    """
    try:
        learning.note_text_correction(workspace.get_file(file_id), before, after, language=language)
    except Exception:  # noqa: BLE001 — auxiliary work, never the user's problem
        logger.warning("could not learn from a correction of the %s text", kind, exc_info=True)


def _count_against_the_rules(file_id: int, kind: str, language: str) -> None:
    """This text was written under rules and had to be corrected anyway.

    Not proof that any one of them is wrong — a rule steps aside only once it
    has been written against as often as it was found. But without this the
    first rule somebody accepts would stand for good, which is the imprinting
    the spellings solve with the same arithmetic.
    """
    stored = get_text(file_id, kind, language)
    if not stored or not stored.get("rules_used"):
        return
    try:
        learning.note_rules_contradicted(
            [int(part) for part in stored["rules_used"].split(",") if part.strip()]
        )
    except Exception:  # noqa: BLE001 — auxiliary work, never the user's problem
        logger.warning("could not count a correction against the rules", exc_info=True)


def _maybe_learn_rules(file_id: int, kind: str) -> None:
    """Let the corrections of this scope be distilled into rules, eventually.

    Does nothing most of the time: the distillation waits until enough files
    have been corrected to say anything general (services/learning.py). Its
    own failure never reaches the edit — the text is saved either way.
    """
    try:
        learning.request_rule_learning(workspace.get_file(file_id), kind)
    except Exception:  # noqa: BLE001 — auxiliary work, never the user's problem
        logger.warning("could not queue the rule distillation", exc_info=True)


def _workspace_copy_path(file_id: int, kind: str, language: str) -> Path | None:
    file_row = workspace.get_file(file_id)
    if file_row is None:
        return None
    project = workspace.get_project(file_row["project_id"])
    if project is None:
        return None
    stem = Path(file_row["rel_path"]).stem
    suffix = f"{kind}.{language}" if language else kind
    return workspace.project_dir(project) / "transcripts" / f"{stem}.{suffix}.md"


def _write_workspace_copy(file_id: int, kind: str, language: str, content: str) -> None:
    target = _workspace_copy_path(file_id, kind, language)
    if target is None:
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def _remove_workspace_copy(file_id: int, kind: str, language: str) -> None:
    target = _workspace_copy_path(file_id, kind, language)
    if target is not None:
        target.unlink(missing_ok=True)


# ── text chunking for already-joined text (translation input) ─────────


def _chunk_text(text: str, max_chars: int = chunking.DEFAULT_MAX_CHARS) -> list[str]:
    """Split plain text into chunks along paragraph, then line boundaries."""
    if len(text) <= max_chars:
        return [text]
    parts: list[str] = []
    current = ""
    for block in text.split("\n\n"):
        while len(block) > max_chars:  # oversized paragraph: fall back to lines
            head, _, block = block.partition("\n")
            if not head:
                head, block = block[:max_chars], block[max_chars:]
            if len(current) + len(head) + 1 > max_chars and current:
                parts.append(current)
                current = ""
            current = f"{current}\n{head}" if current else head
        candidate = f"{current}\n\n{block}" if current else block
        if len(candidate) > max_chars and current:
            parts.append(current)
            current = block
        else:
            current = candidate
    if current:
        parts.append(current)
    return parts


# ── one piece through the LLM, complete ──────────────────────────────

# Below this a cut-off answer is no longer a size problem — splitting further
# would only shred the text without ever getting a complete answer.
MIN_SPLIT_CHARS = 800


class SizeLimit:
    """How much this endpoint managed to answer completely, for one run.

    Once a model has shown that a 6000-character piece is more than it can
    answer, every following piece is split up front. Without that memory a
    two-hour recording would pay for a cut-off answer on every single chunk.
    """

    def __init__(self) -> None:
        self.max_chars = 0  # 0: nothing learned yet, send the piece as it is
        self.lean = False  # no room for what was learned from corrections
        self.learned_used = False  # an answer was written with it

    def too_big(self, text: str) -> bool:
        return bool(self.max_chars) and len(text) > self.max_chars

    def shrink_to(self, chars: int) -> None:
        learned = max(MIN_SPLIT_CHARS, chars)
        self.max_chars = min(self.max_chars, learned) if self.max_chars else learned


def does_not_fit(error: Exception) -> bool:
    """Whether a call failed on the size of the request or of its answer."""
    return isinstance(error, llm.TruncatedAnswer) or llm.is_context_error(error)


def _within_budget(full: str, lean: str, limit: SizeLimit) -> str:
    """The prompt to send, once this model has shown what it can answer.

    What was learned from corrections is the first thing to go: every
    character of it is one the section itself does not get, and the section
    has to come back complete either way.
    """
    return lean if limit.lean or limit.max_chars else full


def chat_pieces(
    system_prompt: str,
    user_text: str,
    model_override: str = "",
    context: str = "",
    limit: SizeLimit | None = None,
    lean_prompt: str = "",
) -> list[str]:
    """Answers for one piece of text — more than one when it had to be split.

    No token cap is sent, so the endpoint answers as far as its context
    allows. Should the answer still be cut off, the piece is split and sent
    again instead of storing a shortened transcript: a two-hour recording has
    to come back complete, whatever context window the model brings. Pass the
    same `limit` for all pieces of one run so the split size is learned once.

    `lean_prompt` is the system prompt without its optional part. It takes over
    for the rest of the run before the first piece is split.
    """
    limit = limit if limit is not None else SizeLimit()
    if lean_prompt:
        system_prompt = _within_budget(system_prompt, lean_prompt, limit)
    if not limit.too_big(user_text):
        content = user_text
        if context:
            content = (
                f"(Kontext des vorherigen Abschnitts, nicht erneut ausgeben: "
                f"{context})\n\n{content}"
            )
        try:
            answer = llm.chat(
                [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": content},
                ],
                model_override=model_override,
            ).strip()
            if lean_prompt and system_prompt != lean_prompt:
                limit.learned_used = True
            return [answer]
        except llm.LLMError as exc:
            if not does_not_fit(exc):
                raise
            if lean_prompt and system_prompt != lean_prompt:
                limit.lean = True
                return chat_pieces(lean_prompt, user_text, model_override, context, limit)
            if len(user_text) <= MIN_SPLIT_CHARS:
                raise  # even a short piece does not fit: the model is too small
            limit.shrink_to(len(user_text) // 2)

    pieces: list[str] = []
    for index, part in enumerate(_chunk_text(user_text, max_chars=limit.max_chars)):
        # the context belongs to the first part only — the others follow their
        # own predecessor, which the model has just seen
        pieces.extend(
            chat_pieces(system_prompt, part, model_override, context if index == 0 else "", limit)
        )
    return pieces


# ── which steps are already on their way ─────────────────────────────

DEFAULT_TARGET_LANGUAGE = "en"


def step_key(step: str, target_language: str = "") -> str:
    """Identity of one pipeline step for a file.

    A translation is one step *per language*, so a running English translation
    must not swallow the request for a Russian one.
    """
    if step != "translate":
        return step
    return f"translate:{target_language or DEFAULT_TARGET_LANGUAGE}"


def active_steps(file_id: int) -> dict[str, dict[str, Any]]:
    """Step keys already queued or running for the file → the job doing them."""
    taken: dict[str, dict[str, Any]] = {}
    for job in job_queue.active_jobs_for_file("llm_process", file_id):
        payload = job.get("payload") or {}
        target = payload.get("target_language", "")
        for step in payload.get("steps") or ["cleanup"]:
            taken.setdefault(step_key(step, target), job)
    return taken


def pending_steps(
    file_id: int, steps: list[str], target_language: str = ""
) -> tuple[list[str], dict[str, Any] | None]:
    """The requested steps nobody is working on yet, plus the job that covers
    the first requested step when there is one.

    Enqueueing a step twice only overwrites the first result and blocks the LLM
    lane for nothing — but a step that is merely *next to* a running one has to
    start, otherwise a translation requested during a cleanup is lost silently.
    """
    taken = active_steps(file_id)
    remaining = [s for s in steps if step_key(s, target_language) not in taken]
    covering = taken.get(step_key(steps[0], target_language)) if steps else None
    return remaining, covering


# ── automatic chaining after transcription ───────────────────────────


def maybe_enqueue_auto_process(file_id: int, session_id: str = "") -> dict[str, Any] | None:
    """After a finished transcription: enqueue the project's follow-up steps.

    Runs only when the project has auto-processing enabled and an LLM is
    configured; translation is added when the project sets a target language.
    """
    file_row = workspace.get_file(file_id)
    if file_row is None or file_row["status"] != "done":
        return None
    project = workspace.get_project(file_row["project_id"])
    if not project or not project.get("auto_process"):
        return None
    if llm.llm_location() == "none":
        return None

    steps = ["cleanup"]
    target = file_row.get("target_language") or project.get("auto_language") or ""
    if target:
        steps.append("translate")
    steps, covering = pending_steps(file_id, steps, target)
    if not steps:  # the user already started it by hand
        return covering
    return job_queue.enqueue(
        "llm_process",
        payload={"file_id": file_id, "steps": steps, "target_language": target, "model": ""},
        file_id=file_id,
        project_id=file_row["project_id"],
        session_id=session_id,
    )


# ── pipeline steps ────────────────────────────────────────────────────


NO_TEXT_MESSAGE = "Das Transkript enthält keinen Text — bitte neu transkribieren"


def segments_text(segments: list[dict[str, Any]]) -> str:
    """The transcript as plain text, blank segments left out.

    A recording without speech yields segments that carry no text. Joined
    unfiltered they look like content ("\\n\\n\\n"), and every step downstream
    then works on nothing: the LLM answers that it was given no text, and the
    PDF export puts a header over an empty page.
    """
    return "\n".join(s["text"].strip() for s in segments if s["text"].strip())


def _refuse_empty(result: str, step: str) -> None:
    """Never store an empty result.

    A stored empty text counts as "done" everywhere afterwards: the PDF export
    builds on it and comes out blank, and the file looks processed. Failing the
    job instead puts the reason in front of the user.
    """
    if not result.strip():
        raise RuntimeError(f"{step} ohne Ergebnis — das LLM hat keinen Text geliefert")


# ── the promise of a reproducing type ───────────────────────────────
#
# A song, a poem, a speech, a roleplay: the cleanup corrects spelling and
# drops filler words, and that is all it may do. Whether it did is not left to
# the prompt alone — a model that summarizes a section instead of cleaning it
# gives itself away by how little of the section is left in its answer.
# Measured on the distinct words of four letters or more (short filler words
# are exactly what may disappear), a real cleanup keeps nearly all of them,
# where a summary keeps a fraction. Half is a wide margin either way.
MIN_KEPT_SHARE = 0.5

SUMMARIZED_MESSAGE = (
    "Das Modell hat Abschnitt {index}/{total} zusammengefasst statt ihn zu bereinigen — "
    "bei diesem Transkripttyp muss der Text vollständig zurückkommen. Bitte ein anderes "
    "Modell verwenden, oder im Transkripttyp „Aufbereitung schreibt ein eigenes Dokument“ "
    "einschalten, wenn genau das gewollt ist"
)


def _keeps_the_text(source: str, answer: str) -> bool:
    """Whether an answer still carries the section it was given."""
    source_words = llm.word_set(source)
    if len(source_words) < llm.MIN_WORDS_TO_JUDGE:
        return True
    return len(source_words & llm.word_set(answer)) >= MIN_KEPT_SHARE * len(source_words)


# How much of a step's progress the reading of the whole transcript may take.
# The digests are short answers over the same text the step itself works on,
# so they are the cheaper half by a wide margin.
OVERVIEW_PROGRESS_SHARE = 30


def cleanup_segments(
    segments: list[dict[str, Any]],
    type_prompt: str,
    model_override: str,
    cancel: threading.Event,
    report: Callable[[int, str], None],
    progress_range: tuple[int, int] = (0, 100),
    *,
    condense: bool = False,
    glossary: str = "",
    rules: str = "",
    limit: SizeLimit | None = None,
) -> str:
    """LLM cleanup of raw segments, chunk by chunk — also used by the public API.

    Every sentence comes back: the text is worked on in chunks and nothing
    here condenses. `glossary` is what the whole recording is called and how
    it spells its names (`overview.Overview.as_glossary`), which is all a step
    that has to reproduce its material may be shown; the caller decides
    whether that reading is worth its calls. `rules` is what was
    learned from earlier corrections (`learning.prompt_block`), and the first
    thing left out when the model has no room for it.
    `condense` says that the type turns its material into something else — it
    switches the guard below off, for the caller that ends up here although
    the type would rather have written a document of its own.
    """
    chunks = chunking.chunk_segments(segments)
    bare_prompt = CLEANUP_SYSTEM_PROMPT
    if type_prompt:
        bare_prompt += TYPE_CONTEXT_HEADING + type_prompt
    # only the recording's name and its spellings, never the summary: this
    # step has to hand back every sentence of its section
    system_prompt = bare_prompt + rules + glossary

    parts: list[str] = []
    limit = limit if limit is not None else SizeLimit()
    for i, chunk in enumerate(chunks):
        if cancel.is_set():
            raise JobCancelled()
        report_step(report, progress_range, i, len(chunks), "Bereinigung")
        learned_used = limit.learned_used
        pieces = chat_pieces(
            system_prompt,
            chunk.own_text,
            model_override,
            chunk.context_text,
            limit,
            lean_prompt=bare_prompt + glossary,
        )
        if not condense and not _keeps_the_text(chunk.own_text, "\n".join(pieces)):
            # Asked again without the orientation, which is the likeliest
            # reason a model shortened its section towards the whole — so only
            # where there was one. A type that condenses on purpose is never
            # judged this way.
            if glossary or rules:
                logger.warning(
                    "cleanup answer for chunk %d/%d kept too little of it — asking again "
                    "without the overview",
                    i + 1,
                    len(chunks),
                )
                limit.learned_used = learned_used  # that answer is thrown away
                pieces = chat_pieces(
                    bare_prompt, chunk.own_text, model_override, chunk.context_text, limit
                )
            if not (glossary or rules) or not _keeps_the_text(chunk.own_text, "\n".join(pieces)):
                raise RuntimeError(SUMMARIZED_MESSAGE.format(index=i + 1, total=len(chunks)))
        parts.extend(pieces)

    return "\n\n".join(parts)


def whole_text_overview(
    file_id: int,
    type_prompt: str,
    model_override: str,
    cancel: threading.Event,
    report: Callable[[int, str], None],
    progress_range: tuple[int, int],
    limit: SizeLimit | None = None,
    segments: list[dict[str, Any]] | None = None,
) -> overview.Overview:
    """The file's overview, and the title it found for the recording.

    The single place a step asks for the whole recording: read once per file
    and kept, so the steps of one job — and a translation started later —
    share it. The title is offered to the file right here: everything else
    about the recording is stated once, and so is its name.

    The transcript is only fetched when there is nothing to reuse — a caller
    that has it already hands it over, one that does not (a translation from
    a stored cleanup) never reads it for a cache hit.
    """
    whole = overview.ensure(
        file_id,
        lambda: transcripts.list_segments(file_id) if segments is None else segments,
        type_prompt,
        model_override,
        cancel,
        report,
        progress_range,
        limit,
    )
    if whole.title:
        workspace.apply_suggested_title(file_id, whole.title)
    return whole


def run_cleanup(
    file_id: int,
    type_prompt: str,
    model_override: str,
    cancel: threading.Event,
    report: Callable[[int, str], None],
    progress_range: tuple[int, int] = (0, 100),
    condense: bool = False,
    whole: overview.Overview | None = None,
) -> tuple[str, overview.Overview]:
    """The cleanup step for one file, and the reading it was done with.

    Which way it runs is decided here, where the transcript type is known: a
    type that reproduces its material is cleaned chunk by chunk, a type that
    writes something of its own has its instruction run once over the whole
    recording. What the export then does with the result is a separate
    question (`project_types.is_verbatim`) and none of this step's business.
    """
    segments = transcripts.list_segments(file_id)
    if not segments:
        raise RuntimeError("No segments — transcribe the file first")
    if not segments_text(segments):
        raise RuntimeError(NO_TEXT_MESSAGE)

    limit = SizeLimit()  # what this model can answer is learned once per step
    reading, working = split_range(progress_range, OVERVIEW_PROGRESS_SHARE)
    if whole is None:
        whole = whole_text_overview(
            file_id, type_prompt, model_override, cancel, report, reading, limit, segments
        )
    rules, used = learning.prompt_block(workspace.get_file(file_id), "cleanup")
    if condense and whole.digests:
        result = overview.reduce_document(
            whole.digests, type_prompt, model_override, cancel, report, working, limit, rules
        )
    else:
        result = cleanup_segments(
            segments,
            type_prompt,
            model_override,
            cancel,
            report,
            working,
            condense=condense,
            glossary=whole.as_glossary(),
            rules=rules,
            limit=limit,
        )
    _refuse_empty(result, "Bereinigung")
    save_text(
        file_id,
        "cleanup",
        result,
        model=model_override,
        rules_used=used if limit.learned_used else [],
    )
    return result, whole


def run_translation(
    file_id: int,
    source_text: str,
    target_language: str,
    type_prompt: str,
    model_override: str,
    cancel: threading.Event,
    report: Callable[[int, str], None],
    progress_range: tuple[int, int] = (0, 100),
    glossary: str = "",
    translate_prompt: str = "",
    rules: str = "",
    rules_used: list[int] | None = None,
) -> str:
    """Translate one file's text, chunk by chunk.

    `translate_prompt` is what the transcript type says a translation of this
    material has to sound like; empty falls back to the default, which is the
    register rule that used to be written into `TRANSLATE_SYSTEM_PROMPT`
    itself. `rules` is what was learned from earlier corrections
    (`learning.prompt_block`).
    """
    system_prompt = TRANSLATE_SYSTEM_PROMPT.format(language=language_name(target_language))
    system_prompt += "\n\n" + (translate_prompt or project_types.default_translate_prompt())
    # what the type says about the transcript decides the wording just as much
    # as it does for the cleanup — that is where "this is a sermon" is written
    if type_prompt:
        system_prompt += TYPE_CONTEXT_HEADING + type_prompt
    bare_prompt = system_prompt
    # the terms of the whole recording work as a glossary here: without them
    # the same name arrives transliterated three different ways across chunks.
    # The summary stays out — a translation has to be complete, too.
    system_prompt += rules + glossary

    chunks = _chunk_text(source_text)
    parts: list[str] = []
    limit = SizeLimit()
    for i, chunk in enumerate(chunks):
        if cancel.is_set():
            raise JobCancelled()
        report_step(report, progress_range, i, len(chunks), "Übersetzung")
        parts.extend(
            chat_pieces(
                system_prompt,
                chunk,
                model_override,
                limit=limit,
                lean_prompt=bare_prompt + glossary,
            )
        )

    result = "\n\n".join(parts)
    _refuse_empty(result, "Übersetzung")
    save_text(
        file_id,
        "translation",
        result,
        language=target_language,
        model=model_override,
        rules_used=(rules_used or []) if limit.learned_used else [],
    )
    return result


def handle_llm_process_job(
    job: dict[str, Any], cancel: threading.Event, report: Callable[[int, str], None]
) -> None:
    """Job handler: run the requested pipeline steps for one file.

    Payload: {"file_id": int, "steps": ["cleanup", "translate"],
              "target_language": "en", "model": ""}
    """
    payload = job["payload"]
    file_id = int(payload["file_id"])
    steps = payload.get("steps") or ["cleanup"]
    model_override = payload.get("model", "")

    file_row = workspace.get_file(file_id)
    if file_row is None:
        raise RuntimeError(f"File {file_id} not found")
    project = workspace.get_project(file_row["project_id"])
    # the file's own type where it has one, its project's otherwise — a
    # project may hold a song next to an interview
    type_row = project_types.for_file(project, file_row)
    type_prompt = type_row.get("type_prompt") or ""
    # whether this type reproduces its material or writes something of its
    # own decides how the cleanup runs; a file without a type reproduces
    condense = project_types.condenses(type_row)

    total_steps = len(steps)
    cleaned: str | None = None
    # the reading of the recording is shared by the steps of this job, so a
    # translation behind a cleanup neither reads nor condenses it again
    whole: overview.Overview | None = None

    for step_index, step in enumerate(steps):
        lo = 100 * step_index // total_steps
        hi = 100 * (step_index + 1) // total_steps
        if step == "cleanup":
            cleaned, whole = run_cleanup(
                file_id, type_prompt, model_override, cancel, report, (lo, hi), condense, whole
            )
        elif step == "translate":
            target = payload.get("target_language") or DEFAULT_TARGET_LANGUAGE
            source = cleaned
            if source is None:
                existing = get_text(file_id, "cleanup")
                source = existing["content"] if existing else None
            if source is None:
                source = segments_text(transcripts.list_segments(file_id))
            if not source.strip():
                raise RuntimeError(NO_TEXT_MESSAGE)
            reading, working = split_range((lo, hi), OVERVIEW_PROGRESS_SHARE)
            if whole is None:
                whole = whole_text_overview(
                    file_id, type_prompt, model_override, cancel, report, reading
                )
            rules, used = learning.prompt_block(file_row, "translate")
            run_translation(
                file_id,
                source,
                target,
                type_prompt,
                model_override,
                cancel,
                report,
                working,
                whole.as_glossary(),
                translate_prompt=type_row.get("type_translate_prompt") or "",
                rules=rules,
                rules_used=used,
            )
        else:
            raise RuntimeError(f"Unknown pipeline step: {step}")

    report(100, "Aufbereitung abgeschlossen")
