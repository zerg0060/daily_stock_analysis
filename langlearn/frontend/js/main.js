/* Global interactions and application bootstrap */

async function likePost(postId, button) {
  try {
    const result = await api(`/community/posts/${postId}/like`, { method: "POST" });
    button.classList.toggle("liked", result.liked);
    const count = button.querySelector(".like-count");
    if (count) count.textContent = result.likes;
  } catch (err) {
    toast(err.message, "error");
  }
}

async function handleFinishAction(action) {
  const lesson = state.lesson;
  if (!lesson) return;
  if (action === "courses") {
    const language = lesson.language;
    closeLesson();
    state.lang = language;
    navigate("courses");
  } else if (action === "again") {
    state.session = newSession(lesson, "vocab");
    renderLesson();
  } else if (action === "next") {
    await nextLessonAfterFinish();
  }
}

document.addEventListener("click", async (event) => {
  const target = event.target.closest(
    "[data-modal-close],[data-auth-tab],[data-auth-lang],[data-demo],[data-placement]," +
      "[data-nav],[data-logout],[data-profile],[data-course-lang],[data-community-lang]," +
      "[data-lesson],[data-close-lesson],[data-step],[data-vocab],[data-answer],[data-next]," +
      "[data-next-step],[data-play-audio],[data-mic],[data-speaking-manual],[data-skip-speaking]," +
      "[data-finish-action],[data-like],[data-comments]"
  );
  if (!target) return;

  if (target.hasAttribute("data-modal-close")) return closeModal();
  if (target.dataset.authTab) return renderAuth(target.dataset.authTab);
  if (target.dataset.authLang) return setAuthLanguage(target.dataset.authLang);
  if (target.hasAttribute("data-demo")) {
    const account = document.getElementById("login-account");
    const password = document.getElementById("login-password");
    if (account) account.value = "demo";
    if (password) password.value = "demo1234";
    return handleLogin("demo", "demo1234");
  }
  if (target.dataset.placement) return openPlacement(target.dataset.placement);
  if (target.dataset.nav) return navigate(target.dataset.nav);
  if (target.hasAttribute("data-logout")) return logout();
  if (target.hasAttribute("data-profile")) return openProfile();
  if (target.dataset.courseLang) {
    state.lang = target.dataset.courseLang;
    return navigate("courses");
  }
  if (target.dataset.communityLang) {
    state.communityLang = target.dataset.communityLang;
    return navigate("community");
  }
  if (target.dataset.lesson) return openLesson(target.dataset.lesson, target.dataset.step);
  if (target.hasAttribute("data-close-lesson")) return closeLesson();
  if (target.dataset.step) return goStep(target.dataset.step);
  if (target.dataset.vocab !== undefined) return answerVocab(target.dataset.vocab === "1");
  if (target.dataset.answer !== undefined) {
    const choice = Number(target.dataset.answer);
    if (target.dataset.kind === "grammar") return answerGrammar(choice);
    if (target.dataset.kind === "listening") return answerListening(choice);
    return;
  }
  if (target.dataset.next === "grammar") return nextGrammar();
  if (target.dataset.next === "listening") return nextListening();
  if (target.dataset.nextStep) return goStep(target.dataset.nextStep);
  if (target.dataset.playAudio) {
    speak(target.dataset.playAudio, state.lesson ? state.lesson.speech : "en-US");
    return;
  }
  if (target.hasAttribute("data-mic")) return startRecording();
  if (target.hasAttribute("data-speaking-manual")) {
    const input = document.getElementById("speak-manual");
    return submitSpeaking(input ? input.value : "");
  }
  if (target.hasAttribute("data-skip-speaking")) {
    state.session.done.add("speaking");
    return goStep("finish");
  }
  if (target.dataset.finishAction) return handleFinishAction(target.dataset.finishAction);
  if (target.dataset.like) return likePost(Number(target.dataset.like), target);
  if (target.dataset.comments) return toggleComments(Number(target.dataset.comments));
});

document.addEventListener("submit", async (event) => {
  const form = event.target;
  event.preventDefault();

  if (form.id === "login-form") {
    return handleLogin(
      document.getElementById("login-account").value.trim(),
      document.getElementById("login-password").value
    );
  }
  if (form.id === "register-form") {
    return handleRegister();
  }
  if (form.id === "profile-form") {
    const errorEl = document.getElementById("profile-error");
    try {
      const payload = {
        target_language: document.getElementById("profile-lang").value,
        level: document.getElementById("profile-level").value,
        daily_goal: Number(document.getElementById("profile-goal").value) || 20,
      };
      const data = await api("/auth/profile", { method: "PATCH", body: JSON.stringify(payload) });
      state.user = data.user;
      state.lang = data.user.target_language;
      closeModal();
      await loadProgress();
      renderShell();
      navigate("dashboard");
      toast("设置已更新", "success");
    } catch (err) {
      if (errorEl) errorEl.textContent = err.message;
    }
    return;
  }
  if (form.id === "composer-form") {
    const content = document.getElementById("composer-text").value.trim();
    if (!content) {
      toast("请输入要分享的内容", "error");
      return;
    }
    try {
      await api("/community/posts", {
        method: "POST",
        body: JSON.stringify({
          content,
          language: document.getElementById("composer-lang").value,
          topic: document.getElementById("composer-topic").value,
        }),
      });
      toast("发布成功", "success");
      navigate("community");
    } catch (err) {
      toast(err.message, "error");
    }
    return;
  }
  if (form.id && form.id.startsWith("comment-form-")) {
    const postId = Number(form.id.replace("comment-form-", ""));
    const input = form.querySelector('input[name="content"]');
    const content = input ? input.value.trim() : "";
    if (!content) {
      toast("请输入评论内容", "error");
      return;
    }
    try {
      await api(`/community/posts/${postId}/comments`, {
        method: "POST",
        body: JSON.stringify({ content }),
      });
      input.value = "";
      await refreshComments(postId);
      toast("评论已发布", "success");
    } catch (err) {
      toast(err.message, "error");
    }
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  const modal = document.getElementById("modal-root");
  if (modal && modal.innerHTML.trim()) {
    closeModal();
    return;
  }
  if (document.getElementById("lesson-root").classList.contains("open")) {
    closeLesson();
  }
});

async function boot() {
  try {
    const data = await api("/languages");
    state.languages = data.languages || [];
  } catch (err) {
    state.languages = [];
  }
  if (window.speechSynthesis) window.speechSynthesis.getVoices();

  if (state.token) {
    try {
      const data = await api("/auth/me");
      state.user = data.user;
      state.lang = data.user.target_language;
      renderShell();
      await loadProgress();
      navigate("dashboard");
      return;
    } catch (err) {
      localStorage.removeItem("lg_token");
      state.token = null;
    }
  }
  renderAuth("login");
}

boot();
