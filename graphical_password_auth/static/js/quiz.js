/* Security awareness quiz: instant feedback per question, score checked by the server. */
(function () {
  "use strict";
  const { postJSON } = window.GraphiPass;
  const data = JSON.parse(document.getElementById("quiz-data").textContent);
  const submitUrl = document.getElementById("quiz-root").dataset.submitUrl;
  const answers = {};
  let index = 0;

  const els = {
    card: document.getElementById("quiz-card"),
    number: document.getElementById("quiz-number"),
    bar: document.getElementById("quiz-bar"),
    question: document.getElementById("quiz-question"),
    options: document.getElementById("quiz-options"),
    feedback: document.getElementById("quiz-feedback"),
    next: document.getElementById("quiz-next"),
    result: document.getElementById("quiz-result"),
  };

  function render() {
    const q = data[index];
    els.number.textContent = `Question ${index + 1} of ${data.length}`;
    els.bar.style.width = `${(100 * index) / data.length}%`;
    els.question.textContent = q.question;
    els.options.innerHTML = "";
    els.feedback.hidden = true;
    els.next.hidden = true;
    q.options.forEach((opt) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "quiz-option";
      btn.dataset.key = opt.key;
      const key = document.createElement("span");
      key.className = "key";
      key.textContent = opt.key;
      btn.append(key, document.createTextNode(opt.text));
      btn.addEventListener("click", () => choose(opt.key));
      els.options.appendChild(btn);
    });
  }

  function choose(key) {
    const q = data[index];
    answers[q.id] = key;
    els.options.querySelectorAll(".quiz-option").forEach((btn) => {
      btn.disabled = true;
      if (btn.dataset.key === q.correct) {btn.classList.add("correct");}
      else if (btn.dataset.key === key) {btn.classList.add("wrong");}
    });
    const right = key === q.correct;
    els.feedback.className = `alert mt-3 ${right ? "alert-success" : "alert-danger"}`;
    els.feedback.innerHTML = "";
    const title = document.createElement("strong");
    title.textContent = right ? "Correct! " : `Not quite – the answer is ${q.correct}. `;
    els.feedback.append(title, document.createTextNode(q.explanation));
    els.feedback.hidden = false;
    els.next.hidden = false;
    els.next.innerHTML = index === data.length - 1 ? 'See my score <i class="bi bi-flag"></i>' : 'Next question <i class="bi bi-arrow-right"></i>';
  }

  els.next.addEventListener("click", async () => {
    if (index < data.length - 1) { index += 1; render(); return; }
    els.bar.style.width = "100%";
    const result = await postJSON(submitUrl, { answers });
    els.card.hidden = true;
    els.result.hidden = false;
    els.result.querySelector("[data-score]").textContent = result.success ? `${result.score}%` : "–";
    els.result.querySelector("[data-detail]").textContent = result.success
      ? `You answered ${result.correct} of ${result.total} questions correctly.` + (result.saved ? " Your result has been saved to your account." : " Sign in to save your results.")
      : result.message;
  });

  if (data.length) {render();}
})();
