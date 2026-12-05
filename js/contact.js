(function () {
  function getDict() {
    var lang = document.documentElement.lang || "en";
    var i18n = window.WORKBENCH_I18N || {};
    return i18n[lang] || i18n.en || {};
  }

  function assembleEmail() {
    var userCodes = [105, 115, 108, 97, 109, 116, 101, 109, 114, 108, 97, 110, 54, 54];
    var hostCodes = [103, 109, 97, 105, 108, 46, 99, 111, 109];
    return (
      String.fromCharCode.apply(null, userCodes) +
      String.fromCharCode(64) +
      String.fromCharCode.apply(null, hostCodes)
    );
  }

  document.addEventListener("DOMContentLoaded", function () {
    var emailSlot = document.getElementById("obf-email");
    var revealBtn = document.getElementById("reveal-email-btn");
    var copyBtn = document.getElementById("copy-email-btn");
    var emailRevealed = false;
    var copyResetTimer = null;

    function revealEmailAddress() {
      if (!emailSlot || emailRevealed) return;
      var addr = assembleEmail();
      var link = document.createElement("a");
      link.href = "mailto:" + addr;
      link.textContent = addr;
      emailSlot.removeAttribute("data-i18n");
      emailSlot.classList.remove("muted");
      emailSlot.textContent = "";
      emailSlot.appendChild(link);
      emailRevealed = true;
      if (revealBtn) {
        revealBtn.hidden = true;
      }
      if (copyBtn) {
        copyBtn.hidden = false;
        copyBtn.focus();
      }
    }

    if (revealBtn) {
      revealBtn.addEventListener("click", revealEmailAddress);
    }

    if (copyBtn) {
      copyBtn.addEventListener("click", function () {
        var addr = assembleEmail();
        var dict = getDict();
        var doneText = dict.contact_copied || "Copied!";
        function showCopied() {
          copyBtn.textContent = doneText;
          if (copyResetTimer) window.clearTimeout(copyResetTimer);
          copyResetTimer = window.setTimeout(function () {
            copyBtn.textContent = getDict().contact_copy_btn || "Copy";
          }, 1800);
        }
        function legacyCopy(text) {
          var ta = document.createElement("textarea");
          ta.value = text;
          ta.setAttribute("readonly", "");
          ta.style.position = "fixed";
          ta.style.opacity = "0";
          document.body.appendChild(ta);
          ta.select();
          var copied = false;
          try {
            copied = document.execCommand("copy");
          } catch (_) {
            copied = false;
          }
          document.body.removeChild(ta);
          return copied;
        }
        function handleFallback() {
          if (legacyCopy(addr)) {
            showCopied();
          } else if (emailSlot && emailSlot.querySelector("a")) {
            emailSlot.querySelector("a").focus();
          }
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(addr).then(showCopied).catch(handleFallback);
        } else {
          handleFallback();
        }
      });
    }

    var form = document.getElementById("contact-form");
    if (!form) return;

    var hp = document.getElementById("hp-website");
    var nameEl = document.getElementById("sender-name");
    var emailEl = document.getElementById("sender-email");
    var msgEl = document.getElementById("sender-message");

    var errName = document.getElementById("error-name");
    var errEmail = document.getElementById("error-email");
    var errMsg = document.getElementById("error-message");
    var statusEl = document.getElementById("form-status");

    var lastState = { nameErr: false, emailErr: false, msgErr: false, statusKey: "", statusType: "" };

    function renderMessages() {
      var dict = getDict();
      errName.textContent = lastState.nameErr ? (dict.err_name || "") : "";
      errEmail.textContent = lastState.emailErr ? (dict.err_email || "") : "";
      errMsg.textContent = lastState.msgErr ? (dict.err_msg || "") : "";

      nameEl.setAttribute("aria-invalid", String(lastState.nameErr));
      emailEl.setAttribute("aria-invalid", String(lastState.emailErr));
      msgEl.setAttribute("aria-invalid", String(lastState.msgErr));

      statusEl.className = "form-status";
      if (lastState.statusKey) {
        statusEl.textContent = dict[lastState.statusKey] || "";
        if (lastState.statusType === "ok") {
          statusEl.classList.add("form-status--ok");
        } else if (lastState.statusType === "err") {
          statusEl.classList.add("form-status--err");
        }
      } else {
        statusEl.textContent = "";
      }
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      lastState = { nameErr: false, emailErr: false, msgErr: false, statusKey: "", statusType: "" };

      if (hp && hp.value.trim() !== "") {
        lastState.statusKey = "err_bot";
        lastState.statusType = "err";
        renderMessages();
        return;
      }

      var firstBad = null;
      if (nameEl.value.trim().length < 2) {
        lastState.nameErr = true;
        firstBad = firstBad || nameEl;
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(emailEl.value.trim())) {
        lastState.emailErr = true;
        firstBad = firstBad || emailEl;
      }
      if (msgEl.value.trim().length < 10) {
        lastState.msgErr = true;
        firstBad = firstBad || msgEl;
      }

      if (firstBad) {
        renderMessages();
        firstBad.focus();
        return;
      }

      lastState.statusKey = "form_ok";
      lastState.statusType = "ok";
      renderMessages();
      form.reset();
      nameEl.setAttribute("aria-invalid", "false");
      emailEl.setAttribute("aria-invalid", "false");
      msgEl.setAttribute("aria-invalid", "false");
    });

    window.addEventListener("workbench:langchange", renderMessages);
  });
})();
