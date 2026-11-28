export function shuffle(items, random = Math.random) {
  const result = [...items];
  for (let i = result.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [result[i], result[j]] = [result[j], result[i]];
  }
  return result;
}
export function makeExam(questions, now = Date.now()) {
  const tf = questions.filter(q => q.type === 'tf' && q.answer !== null);
  const single = questions.filter(q => q.type === 'single' && q.answer !== null);
  if (tf.length < 50 || single.length < 150) throw new Error('题库不足，无法组卷');
  return { ids: [...shuffle(tf).slice(0, 50), ...shuffle(single).slice(0, 150)].map(q => q.id), answers: {}, index: 0, startedAt: now, deadline: now + 90 * 60000, submittedAt: null };
}
export function grade(exam, byId) {
  const correct = exam.ids.filter(id => exam.answers[id] === byId[id].answer).length;
  const answered = exam.ids.filter(id => Object.hasOwn(exam.answers, id)).length;
  return { correct, answered, unanswered: exam.ids.length - answered, score: correct * 0.5, total: exam.ids.length * 0.5 };
}
export function remaining(exam, now = Date.now()) { return Math.max(0, Math.ceil((exam.deadline - now) / 1000)); }
export function filterQuestions(questions, { type = 'all', topic = 'all', search = '', ids } = {}) {
  const term = search.trim().toLowerCase();
  return questions.filter(q => (type === 'all' || q.type === type) && (topic === 'all' || q.topic === topic) && (!ids || ids.includes(q.id)) && (!term || (q.text + Object.values(q.options).join(' ') + q.number).toLowerCase().includes(term)));
}
export function validProgress(value, byId) {
  if (!value || typeof value !== 'object' || !value.records || typeof value.records !== 'object' || Array.isArray(value.records) || !Array.isArray(value.bookmarks)) throw new Error('不是有效的学习记录文件');
  const records = {};
  for (const [id, r] of Object.entries(value.records)) {
    if (!byId[id] || byId[id].answer === null || !r || !Object.hasOwn(byId[id].options, r.lastAnswer)) continue;
    records[id] = { lastAnswer: r.lastAnswer, correct: r.lastAnswer === byId[id].answer, attempts: Math.max(1, Math.min(1000000, Number(r.attempts) || 1)), updatedAt: Number(r.updatedAt) || 0 };
  }
  return { records, bookmarks: [...new Set(value.bookmarks.filter(id => byId[id]))] };
}
