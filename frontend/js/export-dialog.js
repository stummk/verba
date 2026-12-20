// PDF export dialog — shared by the transcript view and the editor.
//
// Lives outside both views because the export is started from the file row as
// well as from the editor toolbar; the modal hangs in a host of its own at the
// end of <body> so it survives neither view's re-render.

import { api } from "./api.js";
import { el, html, raw, toast } from "./dom.js";
import { labelHelp } from "./help.js";
import { iconButton } from "./icons.js";
import { t } from "./i18n.js";
import { fillLanguageSelect } from "./languages.js";

const COMBINED = "__combined__";
const HOST_ID = "export-modal-host";

function modalHost() {
  let host = el(HOST_ID);
  if (!host) {
    host = document.createElement("div");
    host.id = HOST_ID;
    document.body.appendChild(host);
  }
  return host;
}

export function closeExportDialog() {
  el(HOST_ID)?.replaceChildren();
}

// One row of the order list. The row itself moves, so its place in the DOM is
// the order — there is no second list to keep in step with it.
function orderRow(fileRow, refresh) {
  const row = document.createElement("li");
  row.dataset.fileId = fileRow.id;
  const name = Object.assign(document.createElement("span"), { textContent: fileRow.filename });
  const move = (event, neighbour, place) => {
    if (!neighbour) return;
    neighbour[place](row);
    refresh();
    // moving a node drops its focus; at either end only the other arrow is left
    const button = event.currentTarget;
    (button.disabled ? row.querySelector("button:not(:disabled)") : button)?.focus();
    row.scrollIntoView({ block: "nearest" });
  };
  row.append(
    name,
    iconButton("arrowUp", t("export.moveUp", { name: fileRow.filename }),
      (event) => move(event, row.previousElementSibling, "before")),
    iconButton("arrowDown", t("export.moveDown", { name: fileRow.filename }),
      (event) => move(event, row.nextElementSibling, "after")),
  );
  return row;
}

function fillOrderList(list, files) {
  const refresh = () => {
    for (const row of list.children) {
      const [up, down] = row.querySelectorAll("button");
      up.disabled = row === list.firstElementChild;
      down.disabled = row === list.lastElementChild;
    }
  };
  list.replaceChildren(...files.map((fileRow) => orderRow(fileRow, refresh)));
  refresh();
}

/**
 * Ask for the language and start a PDF export — for one file (`fileId`), for a
 * selection (`files`) or for a whole transcript (`files` and `whole`). Several
 * files end up in one PDF, each a section of it, in the order the dialog's
 * list is brought into.
 *
 * `onStarted` receives the enqueued job, so the caller can follow that one
 * export and nothing else — the editor downloads the PDF as soon as it is
 * finished, and only the export it started itself.
 */
export function openExportDialog({
  fileId = null, files = [], whole = false, projectId = null, onStarted = null,
} = {}) {
  const host = modalHost();
  const single = fileId ?? (!whole && files.length === 1 ? files[0].id : null);
  const sortable = !single && files.length > 1;
  const intro = single
    ? t("export.introFile")
    : (whole ? t("export.introProject") : t("export.introFiles", { count: files.length }));
  host.replaceChildren(html`
    <div class="modal-backdrop">
      <div class="modal">
        <div class="modal-head">
          ${raw(labelHelp(
            `<strong>${t("export.title")}</strong>`, t("export.hint"), "inline-row"
          ))}
          <button class="text-btn small-btn" id="modal-close">${t("common.close")}</button>
        </div>
        <p class="small muted">${intro}</p>
        <label for="export-language">${t("export.language")}</label>
        <select id="export-language"></select>
        <div class="export-order" id="export-order" hidden>
          <span class="small muted" id="export-order-label">${t("export.order")}</span>
          <ol id="export-order-list" aria-labelledby="export-order-label"></ol>
        </div>
        <div class="actions">
          <button id="export-start">${t("export.start")}</button>
        </div>
      </div>
    </div>
  `);

  const select = el("export-language");
  fillLanguageSelect(select, {
    placeholder: t("export.original"),
    label: (name) => t("export.translated", { lang: name }),
  });
  // one PDF holding the original and every stored translation — right
  // below "original", not at the end of a hundred language entries
  select.add(new Option(t("export.combined"), COMBINED), 1);
  select.value = "";
  el("export-order").hidden = !sortable;
  if (sortable) fillOrderList(el("export-order-list"), files);

  el("modal-close").onclick = closeExportDialog;
  host.querySelector(".modal-backdrop").onclick = (event) => {
    if (event.target === event.currentTarget) closeExportDialog();
  };
  el("export-start").onclick = async () => {
    const choice = el("export-language").value;
    const options = choice === COMBINED ? { combine: true } : { language: choice };
    try {
      let job;
      if (single) {
        job = await api.exportFile(single, options);
      } else {
        const order = [...el("export-order-list").children].map((row) => Number(row.dataset.fileId));
        job = await api.exportProject(projectId, { ...options, file_ids: order, whole });
      }
      onStarted?.(job);
      toast(t("export.started"));
      closeExportDialog();
    } catch (error) {
      toast(error.message);
    }
  };
}
