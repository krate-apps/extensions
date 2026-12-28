/**
 * @file Injected Krate chrome: variant select + What's New dialog.
 * @requires window.kr, kr.lib.{variants,i18n,markdown,dom}
 */
;(function (kr) {
	"use strict";
	if (!kr || window.krChromeInit) return;
	window.krChromeInit = true;

	var OVERRIDE_KEY = kr.overrideKey || "kr-theme-variant";
	var t = function (key, fallback) {
		return kr.lib && kr.lib.i18n ? kr.lib.i18n.t(key, fallback) : (fallback || "");
	};
	var variants = (kr.lib && kr.lib.variants) || {
		normalizeVariant: function (v) { return v === "light" ? "light" : "dark"; },
		resolveAutoTheme: function () { return "dark"; }
	};
	var md = kr.lib && kr.lib.markdown;
	var VERSION = kr.version || "";
	var notesCache = {};

	function storedPreference() {
		try {
			return localStorage.getItem(OVERRIDE_KEY);
		} catch (e) {
			return null;
		}
	}

	function setPreference(pref) {
		try {
			if (!pref || pref === "auto") localStorage.removeItem(OVERRIDE_KEY);
			else localStorage.setItem(OVERRIDE_KEY, pref);
		} catch (e) { /* ignore */ }
	}

	function appliedVariant(pref) {
		pref = pref || storedPreference() || "auto";
		if (pref === "dark" || pref === "light") return pref;
		return variants.resolveAutoTheme();
	}

	function applyVariant(pref) {
		var v = appliedVariant(pref);
		var root = document.documentElement;
		root.setAttribute("data-kr-variant", v);
		root.classList.toggle("dark", v === "dark");
		root.setAttribute("data-theme", v);
		if (typeof kr.onVariant === "function") kr.onVariant(v, pref || storedPreference() || "auto");
		return v;
	}

	function markUrl() {
		return kr.path + "images/brand/krate-mark.svg" + (VERSION ? "?kr=" + VERSION : "");
	}

	function setMarkCssVar() {
		try {
			document.documentElement.style.setProperty("--kr-mark-url", 'url("' + markUrl() + '")');
		} catch (e) { /* ignore */ }
	}

	function makeMark(cls) {
		var el = document.createElement("span");
		el.className = cls || "kr-mark";
		el.setAttribute("aria-hidden", "true");
		el.title = "Krate";
		return el;
	}

	function brandToolbar() {
		var tb = document.getElementById("mainwin-toolbar") ||
			document.querySelector(".toolbar");
		if (!tb || tb.querySelector(".kr-tb-brand")) return;
		tb.insertBefore(makeMark("kr-tb-brand"), tb.firstChild);
	}

	function ensureChrome() {
		setMarkCssVar();
		brandToolbar();
		if (document.getElementById("kr-chrome")) return;
		var bar = document.createElement("div");
		bar.id = "kr-chrome";
		bar.setAttribute("role", "group");
		bar.setAttribute("aria-label", t("krAppearance", "Appearance"));

		var sel = document.createElement("select");
		sel.className = "kr-variant";
		sel.setAttribute("aria-label", t("krAppearance", "Appearance"));
		[
			["auto", t("krVariantAuto", "Auto (HarmonyUI)")],
			["dark", t("krVariantDark", "Dark")],
			["light", t("krVariantLight", "Light")]
		].forEach(function (opt) {
			var o = document.createElement("option");
			o.value = opt[0];
			o.textContent = opt[1];
			sel.appendChild(o);
		});
		sel.value = storedPreference() || "auto";
		sel.addEventListener("change", function () {
			setPreference(sel.value);
			applyVariant(sel.value);
		});
		bar.appendChild(sel);

		document.body.appendChild(bar);
	}

	function ensureDialog() {
		var existing = document.getElementById("krWhatsNew");
		if (existing) return existing;
		var overlay = document.createElement("div");
		overlay.id = "krWhatsNew";
		overlay.innerHTML =
			'<div class="kr-wn-panel" role="dialog" aria-modal="true">' +
			'<div class="kr-wn-title"><span></span><button type="button" class="kr-wn-close"></button></div>' +
			'<div class="kr-wn-body"></div></div>';
		overlay.querySelector(".kr-wn-title span").textContent =
			t("kr_wn_title", "What's new in Krate");
		var close = overlay.querySelector(".kr-wn-close");
		close.textContent = t("kr_wn_close", "Close");
		close.addEventListener("click", function () { overlay.removeAttribute("data-open"); });
		overlay.addEventListener("click", function (e) {
			if (e.target === overlay) overlay.removeAttribute("data-open");
		});
		document.addEventListener("keydown", function (e) {
			if (e.key === "Escape") overlay.removeAttribute("data-open");
		});
		document.body.appendChild(overlay);
		return overlay;
	}

	function localUrl(path) {
		return kr.path + path + (VERSION ? "?kr=" + VERSION : "");
	}

	function fetchText(url) {
		if (notesCache[url] != null) return Promise.resolve(notesCache[url]);
		if (typeof fetch !== "function") return Promise.reject();
		return fetch(url, { credentials: "same-origin" }).then(function (r) {
			if (!r.ok) throw 0;
			return r.text();
		}).then(function (txt) {
			notesCache[url] = txt;
			return txt;
		});
	}

	function renderMarkdown(container, text) {
		if (md && typeof md.renderMarkdown === "function") md.renderMarkdown(container, text);
		else container.appendChild(document.createTextNode(String(text)));
	}

	kr.openWhatsNew = function () {
		var overlay = ensureDialog();
		var body = overlay.querySelector(".kr-wn-body");
		body.textContent = "";
		fetchText(localUrl("changelogs/index.json"))
			.then(function (txt) {
				var idx = JSON.parse(txt);
				if (!Array.isArray(idx) || !idx.length) throw 0;
				var chain = Promise.resolve();
				idx.forEach(function (entry) {
					chain = chain.then(function () {
						return fetchText(localUrl(entry.file)).then(function (mdTxt) {
							var sec = document.createElement("section");
							sec.className = "kr-wn-entry";
							renderMarkdown(sec, mdTxt);
							body.appendChild(sec);
						}).catch(function () { /* skip */ });
					});
				});
				return chain;
			})
			.catch(function () {
				if (body.childNodes.length) return;
				var empty = document.createElement("p");
				empty.className = "kr-wn-empty";
				empty.textContent = t("kr_wn_none", "No release notes yet.");
				body.appendChild(empty);
			});
		overlay.setAttribute("data-open", "1");
	};

	kr.applyVariant = applyVariant;
	kr.getPreference = function () { return storedPreference() || "auto"; };

	function bootChrome() {
		if (!document.body) {
			document.addEventListener("DOMContentLoaded", bootChrome, { once: true });
			return;
		}
		ensureChrome();
		applyVariant(storedPreference() || "auto");
		if (!window.krBrandObserver && typeof MutationObserver === "function") {
			window.krBrandObserver = new MutationObserver(function () {
				brandToolbar();
			});
			window.krBrandObserver.observe(document.body, { childList: true, subtree: true });
		}
	}

	bootChrome();
	window.addEventListener("focus", function () {
		if ((storedPreference() || "auto") === "auto") applyVariant("auto");
	});
})(window.kr);
