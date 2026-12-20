"""PDF export: structuring (rule-based + LLM), deterministic renderer, API."""

from __future__ import annotations

import io
import threading
import time
import zipfile

import pytest

from verba import config, db
from verba.services import pdf, pipeline, workspace
from verba.services.project_types import seed_builtin_types

NO_CANCEL = threading.Event()


def no_report(_percent: int, _message: str) -> None:
    pass


@pytest.fixture()
def data_env(tmp_path):
    settings = config.get_settings()
    settings.general.workspaces_dir = str(tmp_path / "workspaces")
    config.save_settings(settings)
    db.init_db()
    seed_builtin_types()


def make_done_file(tmp_path, name="a.mp3", type_key=None, segments=(("", "Hallo Welt."),)):
    source = tmp_path / name
    source.write_bytes(b"x")
    type_id = None
    if type_key:
        with db.get_conn() as conn:
            row = conn.execute("SELECT id FROM project_types WHERE key = ?", (type_key,)).fetchone()
        type_id = row["id"]
    project = workspace.create_project(f"P-{name}", type_id)
    [file_row] = workspace.import_paths(project, [str(source)])
    workspace.set_file_status(file_row["id"], "done")
    with db.get_conn() as conn:
        for idx, (speaker, text) in enumerate(segments):
            conn.execute(
                "INSERT INTO segments (file_id, idx, start_s, end_s, text, speaker) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (file_row["id"], idx, idx, idx + 1, text, speaker),
            )
    return workspace.get_file(file_row["id"]), workspace.get_project(project["id"])


# ── block parsing (LLM answer → validated structure) ─────────────────


def test_parse_blocks_accepts_json_with_surrounding_prose():
    raw = 'Hier: [{"kind": "paragraph", "text": "Hallo"}, {"kind": "separator"}] fertig.'
    assert pdf._parse_blocks(raw) == [
        {"kind": "paragraph", "text": "Hallo"},
        {"kind": "separator"},
    ]


def test_parse_blocks_filters_unknown_kinds_and_empty_texts():
    raw = (
        '[{"kind": "magic", "text": "x"}, {"kind": "paragraph", "text": "  "}, '
        '{"kind": "heading", "text": "T"}]'
    )
    assert pdf._parse_blocks(raw) == [{"kind": "heading", "text": "T"}]


def test_parse_blocks_rejects_garbage():
    assert pdf._parse_blocks("kein json") is None
    assert pdf._parse_blocks('{"kind": "paragraph"}') is None


def test_parse_blocks_takes_several_arrays_from_one_answer():
    """A local model likes to answer one array per paragraph."""
    raw = (
        '```json\n[{"kind": "paragraph", "text": "Eins"}]\n```\n'
        'und weiter:\n[{"kind": "paragraph", "text": "Zwei"}]'
    )
    assert pdf._parse_blocks(raw) == [
        {"kind": "paragraph", "text": "Eins"},
        {"kind": "paragraph", "text": "Zwei"},
    ]


def test_parse_blocks_ignores_a_bracket_in_the_prose():
    raw = 'Hinweis [nicht json] danach: [{"kind": "heading", "text": "T"}]'
    assert pdf._parse_blocks(raw) == [{"kind": "heading", "text": "T"}]


# ── rule-based structuring ────────────────────────────────────────────


def test_rule_based_paragraphs():
    blocks = pdf._structure_rule_based("Absatz eins.\n\nAbsatz zwei.", "")
    assert blocks == [
        {"kind": "paragraph", "text": "Absatz eins."},
        {"kind": "paragraph", "text": "Absatz zwei."},
    ]


def test_rule_based_stanzas_for_poems():
    blocks = pdf._structure_rule_based("Zeile 1\nZeile 2\n\nZeile 3", "stanzas")
    assert blocks[0] == {"kind": "stanza", "lines": ["Zeile 1", "Zeile 2"]}
    assert blocks[1] == {"kind": "stanza", "lines": ["Zeile 3"]}


def test_rule_based_dialogue_from_speaker_lines():
    blocks = pdf._structure_rule_based("Anna: Hallo.\nOhne Sprecher.", "dialogue")
    assert blocks[0] == {"kind": "dialogue", "speaker": "Anna", "text": "Hallo."}
    assert blocks[1] == {"kind": "paragraph", "text": "Ohne Sprecher."}


# ── base text selection ───────────────────────────────────────────────


def test_base_text_prefers_cleanup(data_env, tmp_path):
    file_row, _project = make_done_file(tmp_path)
    pipeline.save_text(file_row["id"], "cleanup", "Bereinigt.")
    assert pdf._base_text(file_row["id"], "", "") == "Bereinigt."


def test_base_text_dialogue_structures_use_segment_speakers(data_env, tmp_path):
    file_row, _project = make_done_file(
        tmp_path, type_key="interview", segments=(("Anna", "Hallo."), ("Ben", "Hi."))
    )
    pipeline.save_text(file_row["id"], "cleanup", "ohne sprecher")
    assert pdf._base_text(file_row["id"], "dialogue", "") == "Anna: Hallo.\nBen: Hi."
    assert pdf._base_text(file_row["id"], "script", "") == "Anna: Hallo.\nBen: Hi."
    # every other structure works from the cleaned-up text
    assert pdf._base_text(file_row["id"], "paragraphs", "") == "ohne sprecher"


def test_base_text_missing_translation_raises(data_env, tmp_path):
    file_row, _project = make_done_file(tmp_path)
    with pytest.raises(RuntimeError, match="Übersetzung"):
        pdf._base_text(file_row["id"], "", "en")


def test_base_text_ignores_an_empty_derived_text(data_env, tmp_path):
    """An empty cleanup (failed LLM run) must not empty the PDF."""
    file_row, _project = make_done_file(tmp_path)
    pipeline.save_text(file_row["id"], "cleanup", "   ")
    assert pdf._base_text(file_row["id"], "paragraphs", "") == "Hallo Welt."

    pipeline.save_text(file_row["id"], "translation", "  ", language="en")
    with pytest.raises(RuntimeError, match="Übersetzung"):
        pdf._base_text(file_row["id"], "", "en")


def test_base_text_refuses_a_transcript_without_text(data_env, tmp_path):
    """Blank segments used to reach the renderer as pure whitespace."""
    file_row, _project = make_done_file(tmp_path, segments=(("", "  "), ("", "")))
    with pytest.raises(RuntimeError, match="keinen Text"):
        pdf._base_text(file_row["id"], "paragraphs", "")
    with pytest.raises(RuntimeError, match="keinen Text"):
        pdf._base_text(file_row["id"], "dialogue", "")


def test_base_text_skips_blank_segments_in_dialogue(data_env, tmp_path):
    file_row, _project = make_done_file(
        tmp_path, type_key="interview", segments=(("Anna", "Hallo."), ("Ben", "  "))
    )
    assert pdf._base_text(file_row["id"], "dialogue", "") == "Anna: Hallo."


# ── stage 1 with LLM (fake chat) ──────────────────────────────────────


def configure_llm():
    settings = config.get_settings()
    settings.llm.mode = "openai"
    settings.llm.base_url = "https://api.example.com/v1"
    settings.llm.model = "m"
    config.save_settings(settings)


def test_build_document_uses_llm_blocks(data_env, tmp_path, monkeypatch):
    configure_llm()
    file_row, project = make_done_file(tmp_path, type_key="protocol")
    monkeypatch.setattr(
        "verba.services.llm.chat",
        lambda messages, **kw: '[{"kind": "heading", "text": "Speech"}]',
    )
    doc = pdf.build_document(file_row, project, "", NO_CANCEL, no_report)
    assert doc["blocks"] == [{"kind": "heading", "text": "Speech"}]


def test_build_document_falls_back_on_bad_llm_answer(data_env, tmp_path, monkeypatch):
    configure_llm()
    file_row, project = make_done_file(tmp_path, type_key="protocol")
    monkeypatch.setattr("verba.services.llm.chat", lambda messages, **kw: "kein json")
    doc = pdf.build_document(file_row, project, "", NO_CANCEL, no_report)
    assert doc["blocks"] == [{"kind": "paragraph", "text": "Hallo Welt."}]


LONG_TEXT = (
    "Sehr geehrte Damen und Herren, ich freue mich, heute hier zu sein und "
    "über die Zukunft unserer Stadt zu sprechen. Verkehr, Wohnraum und "
    "Bildung bestimmen den Alltag vieler Menschen. Deshalb schlagen wir ein "
    "Programm vor, das Radwege ausbaut, Schulen saniert und Wohnungen "
    "bezahlbar hält. Vielen Dank für ihre Aufmerksamkeit."
)

REFUSAL = (
    '[{"kind": "heading", "text": "Transcription Status"}, '
    '{"kind": "paragraph", "text": "No speech text was provided for '
    "transcription. Please paste the full text of the speech you wish to edit "
    'so I can format it according to your guidelines."}]'
)


def test_build_document_falls_back_when_the_llm_ignored_the_text(data_env, tmp_path, monkeypatch):
    """The reported failure: the model answers *about* the task, not with it."""
    configure_llm()
    file_row, project = make_done_file(tmp_path, type_key="protocol")
    pipeline.save_text(file_row["id"], "cleanup", LONG_TEXT)
    monkeypatch.setattr("verba.services.llm.chat", lambda messages, **kw: REFUSAL)

    doc = pdf.build_document(file_row, project, "", NO_CANCEL, no_report)

    assert doc["blocks"] == [{"kind": "paragraph", "text": LONG_TEXT}]
    assert "Transcription Status" not in pdf.blocks_text(doc["blocks"])


def test_build_document_keeps_a_condensed_llm_answer(data_env, tmp_path, monkeypatch):
    """A protocol type may condense — that must still count as the material."""
    configure_llm()
    file_row, project = make_done_file(tmp_path, type_key="protocol")
    pipeline.save_text(file_row["id"], "cleanup", LONG_TEXT)
    answer = (
        '[{"kind": "list", "title": "To-dos", "items": '
        '["Radwege ausbauen", "Schulen sanieren", "Wohnungen bezahlbar halten"]}]'
    )
    monkeypatch.setattr("verba.services.llm.chat", lambda messages, **kw: answer)

    doc = pdf.build_document(file_row, project, "", NO_CANCEL, no_report)

    assert doc["blocks"][0]["kind"] == "list"


def test_build_document_without_type_never_calls_llm(data_env, tmp_path, monkeypatch):
    configure_llm()
    file_row, project = make_done_file(tmp_path)

    def boom(*args, **kwargs):
        raise AssertionError("LLM darf ohne Typ nicht aufgerufen werden")

    monkeypatch.setattr("verba.services.llm.chat", boom)
    doc = pdf.build_document(file_row, project, "", NO_CANCEL, no_report)
    assert doc["blocks"] == [{"kind": "paragraph", "text": "Hallo Welt."}]


def test_build_document_includes_file_header(data_env, tmp_path):
    file_row, project = make_done_file(tmp_path)
    with db.get_conn() as conn:
        conn.execute(
            "UPDATE files SET header_left = 'Text', header_middle = 'Zusatz', "
            "header_right = 'Prefix' WHERE id = ?",
            (file_row["id"],),
        )
    doc = pdf.build_document(workspace.get_file(file_row["id"]), project, "", NO_CANCEL, no_report)
    assert doc["header_left"] == "Text"
    assert doc["header_middle"] == "Zusatz"
    assert doc["header_right"] == "Prefix"


def test_import_populates_automatic_header_defaults(data_env, tmp_path):
    file_row, _project = make_done_file(tmp_path, name="aufnahme.mp3")
    assert file_row["header_left"] == "aufnahme"
    assert file_row["header_middle"] == ""
    assert file_row["header_right"] == ""


# ── stage 2: renderer ─────────────────────────────────────────────────

ALL_KINDS_DOC = {
    "title": "Titel",
    "date": "2024-08-17",
    "blocks": [
        {"kind": "heading", "text": "Kapitel"},
        {"kind": "paragraph", "text": "Ein Absatz mit Umlauten: äöü und Кириллица."},
        {"kind": "stanza", "lines": ["Vers eins", "Vers zwei"]},
        {"kind": "dialogue", "speaker": "Anna", "text": "Hallo."},
        {"kind": "list", "title": "To-dos", "items": ["eins", "zwei"]},
        {"kind": "separator"},
        {"kind": "paragraph", "text": "Schluss."},
    ],
}


def test_flow_text_repairs_wrapped_running_text():
    assert pdf.flow_text("Ein Satz, der hier\numgebrochen wurde .") == (
        "Ein Satz, der hier umgebrochen wurde."
    )
    assert pdf.flow_text("Hallo,Welt") == "Hallo, Welt"
    # what must stay untouched: decimals, times, URLs
    assert pdf.flow_text("1,5 Grad um 10:30 via https://x.y/z") == (
        "1,5 Grad um 10:30 via https://x.y/z"
    )


def test_running_text_is_justified_but_verses_are_not(tmp_path, monkeypatch):
    aligns: list[str] = []
    original = pdf._Renderer._write

    def spy(self, height, value, align="L"):
        aligns.append(align)
        return original(self, height, value, align)

    monkeypatch.setattr(pdf._Renderer, "_write", spy)
    pdf.render_pdf([dict(ALL_KINDS_DOC, structure="paragraphs")], tmp_path / "out.pdf")

    assert aligns.count("J") == 3  # two paragraphs and the spoken contribution
    assert "J" not in aligns[:1]  # the heading keeps its left alignment


@pytest.mark.parametrize("structure", ["", "paragraphs", "stanzas", "dialogue", "script"])
def test_render_pdf_all_block_kinds(tmp_path, structure):
    target = tmp_path / "out.pdf"
    pdf.render_pdf([dict(ALL_KINDS_DOC, structure=structure)], target)
    assert target.read_bytes().startswith(b"%PDF")


def test_render_pdf_folder_sections_without_toc(tmp_path):
    """Folder export: sections flow with spacing only — one continuous PDF."""
    docs = [dict(ALL_KINDS_DOC, title=f"Datei {i}", structure="paragraphs") for i in range(3)]
    target = tmp_path / "sammel.pdf"
    pdf.render_pdf(docs, target)
    data = target.read_bytes()
    assert data.startswith(b"%PDF")


# ── job handler & API ─────────────────────────────────────────────────


def wait_for_job(client, job_id, timeout=15.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        jobs = {j["id"]: j for j in client.get("/api/jobs").json()}
        job = jobs.get(job_id)
        if job and job["status"] in ("done", "failed", "cancelled"):
            return job
        time.sleep(0.05)
    raise AssertionError("Job wurde nicht fertig")


def _add_done_file(tmp_path, project, name, status="done"):
    """Another file in an existing transcript — with a transcript of its own."""
    source = tmp_path / name
    source.write_bytes(b"x")
    [file_row] = workspace.import_paths(workspace.get_project(project["id"]), [str(source)])
    if status == "done":
        workspace.set_file_status(file_row["id"], "done")
        pipeline.save_text(file_row["id"], "cleanup", f"Text aus {name}.")
    return file_row


def test_export_endpoints_end_to_end(client, tmp_path):
    settings = config.get_settings()
    settings.general.workspaces_dir = str(tmp_path / "workspaces")
    config.save_settings(settings)

    file_row, project = make_done_file(tmp_path, segments=(("", "Erster Satz."),))
    job = client.post(f"/api/files/{file_row['id']}/export", json={}).json()
    finished = wait_for_job(client, job["id"])
    assert finished["status"] == "done", finished

    exports = client.get(f"/api/projects/{project['id']}/exports").json()
    assert [e["name"] for e in exports] == ["a.pdf"]

    download = client.get(f"/api/projects/{project['id']}/exports/a.pdf")
    assert download.status_code == 200
    assert download.content.startswith(b"%PDF")

    assert client.delete(f"/api/projects/{project['id']}/exports/a.pdf").json()["deleted"]
    assert client.get(f"/api/projects/{project['id']}/exports").json() == []


def test_project_export_collects_done_files(client, tmp_path):
    settings = config.get_settings()
    settings.general.workspaces_dir = str(tmp_path / "workspaces")
    config.save_settings(settings)

    file_row, project = make_done_file(tmp_path, name="one.mp3")
    job = client.post(f"/api/projects/{project['id']}/export", json={}).json()
    finished = wait_for_job(client, job["id"])
    assert finished["status"] == "done", finished
    exports = client.get(f"/api/projects/{project['id']}/exports").json()
    assert exports[0]["name"] == f"{project['slug']}.pdf"


def test_a_selection_becomes_one_pdf_of_exactly_those_files(client, tmp_path, monkeypatch):
    """Several files selected: one PDF with a section per file, not one each."""
    settings = config.get_settings()
    settings.general.workspaces_dir = str(tmp_path / "workspaces")
    config.save_settings(settings)

    first, project = make_done_file(tmp_path, name="eins.mp3")
    second = _add_done_file(tmp_path, project, "zwei.mp3")
    _add_done_file(tmp_path, project, "drei.mp3")

    rendered: list[list[dict]] = []
    original = pdf.render_pdf

    def spy(docs, target, **kwargs):
        rendered.append(docs)
        return original(docs, target, **kwargs)

    monkeypatch.setattr(pdf, "render_pdf", spy)

    job = client.post(
        f"/api/projects/{project['id']}/export",
        json={"file_ids": [first["id"], second["id"]]},
    ).json()
    assert wait_for_job(client, job["id"])["status"] == "done"

    # one render, two sections — the third file was not selected
    assert len(rendered) == 1
    assert [doc["title"] for doc in rendered[0]] == ["eins", "zwei"]
    # one PDF, named after the first file and how many follow it
    exports = client.get(f"/api/projects/{project['id']}/exports").json()
    assert [e["name"] for e in exports] == ["eins+1.pdf"]


def test_the_sections_follow_the_order_they_were_asked_in(client, tmp_path, monkeypatch):
    settings = config.get_settings()
    settings.general.workspaces_dir = str(tmp_path / "workspaces")
    config.save_settings(settings)

    first, project = make_done_file(tmp_path, name="a.mp3")
    _add_done_file(tmp_path, project, "b.mp3")
    third = _add_done_file(tmp_path, project, "c.mp3")
    rendered: list[list[str]] = []
    original = pdf.render_pdf

    def spy(docs, target, **kwargs):
        rendered.append([doc["title"] for doc in docs])
        return original(docs, target, **kwargs)

    monkeypatch.setattr(pdf, "render_pdf", spy)

    def export(*files, whole=False) -> str:
        job = client.post(
            f"/api/projects/{project['id']}/export",
            json={"file_ids": [f["id"] for f in files], "whole": whole},
        ).json()
        finished = wait_for_job(client, job["id"])
        assert finished["status"] == "done", finished
        return finished["result"]

    # the whole transcript keeps its name and loses no file the order misses
    assert export(third, first, whole=True) == f"{project['slug']}.pdf"
    assert export(third, first, third) == "c+1.pdf"  # named after the one on top
    assert rendered == [["c", "a", "b"], ["c", "a"]]


def test_a_selection_of_one_file_that_has_no_transcript_is_refused(client, tmp_path):
    settings = config.get_settings()
    settings.general.workspaces_dir = str(tmp_path / "workspaces")
    config.save_settings(settings)

    _done, project = make_done_file(tmp_path, name="eins.mp3")
    pending = _add_done_file(tmp_path, project, "zwei.mp3", status="pending")
    response = client.post(
        f"/api/projects/{project['id']}/export", json={"file_ids": [pending["id"]]}
    )
    assert response.status_code == 422


def test_a_selection_cannot_reach_into_another_transcript(client, tmp_path):
    settings = config.get_settings()
    settings.general.workspaces_dir = str(tmp_path / "workspaces")
    config.save_settings(settings)

    _own, project = make_done_file(tmp_path, name="eins.mp3")
    foreign, _other = make_done_file(tmp_path, name="fremd.mp3")
    response = client.post(
        f"/api/projects/{project['id']}/export", json={"file_ids": [foreign["id"]]}
    )
    assert response.status_code == 404


def test_project_export_requires_done_files(client, tmp_path):
    settings = config.get_settings()
    settings.general.workspaces_dir = str(tmp_path / "workspaces")
    config.save_settings(settings)
    project = workspace.create_project("Leer")
    response = client.post(f"/api/projects/{project['id']}/export", json={})
    assert response.status_code == 422


def test_several_exports_come_down_as_one_zip(client, tmp_path):
    """Multi-select in the export list: one download instead of three."""
    settings = config.get_settings()
    settings.general.workspaces_dir = str(tmp_path / "workspaces")
    config.save_settings(settings)

    project = workspace.create_project("Sammlung")
    exports = pdf.exports_dir(workspace.get_project(project["id"]))
    exports.mkdir(parents=True, exist_ok=True)
    for name in ("eins.pdf", "zwei.pdf", "drei.pdf"):
        (exports / name).write_bytes(b"%PDF-" + name.encode())

    response = client.get(
        f"/api/projects/{project['id']}/exports.zip",
        params={"names": ["eins.pdf", "drei.pdf"]},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    with zipfile.ZipFile(io.BytesIO(response.content)) as bundle:
        assert sorted(bundle.namelist()) == ["drei.pdf", "eins.pdf"]
        assert bundle.read("eins.pdf") == b"%PDF-eins.pdf"


def test_the_zip_refuses_an_export_outside_the_folder(client, tmp_path):
    settings = config.get_settings()
    settings.general.workspaces_dir = str(tmp_path / "workspaces")
    config.save_settings(settings)
    project = workspace.create_project("Sicher")
    response = client.get(
        f"/api/projects/{project['id']}/exports.zip", params={"names": ["../project.json"]}
    )
    assert response.status_code in (403, 404)
    assert client.get(f"/api/projects/{project['id']}/exports.zip").status_code == 422


def test_export_download_rejects_traversal(client, tmp_path):
    settings = config.get_settings()
    settings.general.workspaces_dir = str(tmp_path / "workspaces")
    config.save_settings(settings)
    project = workspace.create_project("Sicher")
    response = client.get(f"/api/projects/{project['id']}/exports/..%2Fproject.json")
    assert response.status_code in (403, 404)
