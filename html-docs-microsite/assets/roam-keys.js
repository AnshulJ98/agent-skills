// roam-keys:start  Harness code for Pi Roam, safe to delete: a widget is a sandboxed frame that Roam
// forwards no key from, so this posts the known chords to the page. Outside Pi Roam it does nothing.
addEventListener("keydown", (e) => {
  if (window.parent === window || typeof pi === "undefined") return;
  if (!e.isTrusted || e.defaultPrevented || e.isComposing || e.keyCode === 229)
    return;
  // Exact modifiers, by physical key: macOS changes event.key under Option.
  const mods =
    (e.ctrlKey ? "C" : "") +
    (e.metaKey ? "M" : "") +
    (e.altKey ? "A" : "") +
    (e.shiftKey ? "S" : "");
  const el = e.composedPath()[0];
  const typing =
    el.isContentEditable ||
    el.matches?.(
      "textarea, select, input:not([type=button], [type=checkbox], [type=radio], [type=range], [type=submit], [type=reset], [type=color], [type=file], [type=image])",
    );
  const known = {
    MA: /^(?!Alt|Meta|Control|Shift)/,
    CA: /^Bracket(Left|Right)$/,
    MS: /^(KeyJ|KeyD|Bracket(Left|Right))$/,
    M: /^(Page(Up|Down)|Digit[1-9]|Key[PKD])$/,
    CM: /^Arrow(Up|Down|Left|Right)$/,
    C: typing ? /^(Slash|Backslash)$/ : /^(Slash|Backslash|Key[HJKL])$/,
  }[mods];
  if (!known?.test(e.code)) return;
  e.preventDefault();
  const { key, code, metaKey, altKey, ctrlKey, shiftKey, repeat } = e;
  window.parent.postMessage(
    {
      type: "roam-key",
      version: 1,
      key,
      code,
      metaKey,
      altKey,
      ctrlKey,
      shiftKey,
      repeat,
    },
    "*",
  );
});
// roam-keys:end
