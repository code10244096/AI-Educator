export const STAGE_SUBJECTS = {
  小学: ['语文', '数学', '英语', '科学'],
  初中: ['语文', '数学', '英语', '物理', '化学', '生物', '政治', '历史', '地理'],
  高中: ['语文', '数学', '英语', '物理', '化学', '生物', '政治', '历史', '地理'],
  大学: ['数学', '大学物理', '大学化学', '大学英语', '计算机', '大学语文', '经济学', '管理学'],
}

/** 题库已入库、浏览/检索应露出的学科（与 backend/bank_subjects.py 对齐） */
export const BANK_SUBJECTS = ['语文', '数学', '英语', '科学']
export const BANK_STAGES = ['小学', '初中', '高中']

const GRADES_BY_STAGE = {
  小学: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级'],
  初中: ['初一', '初二', '初三'],
  高中: ['高一', '高二', '高三'],
  大学: ['本科'],
}

const NAME_EXAMPLES = {
  小学: '例如：三年级2班',
  初中: '例如：初二3班',
  高中: '例如：高一5班',
  大学: '例如：计算机1班',
}

export function gradesFor(stage) {
  return GRADES_BY_STAGE[stage] || GRADES_BY_STAGE['高中']
}

/** 教案生成用年级：按学段联动；无学段时给 1–12 通用列表。值传中文。 */
const LESSON_GRADES_BY_STAGE = {
  小学: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级'],
  初中: ['七年级', '八年级', '九年级'],
  高中: ['高一', '高二', '高三'],
}

const ALL_LESSON_GRADES = [
  '一年级', '二年级', '三年级', '四年级', '五年级', '六年级',
  '七年级', '八年级', '九年级', '十年级', '十一年级', '十二年级',
]

export function lessonGradesFor(stage) {
  return LESSON_GRADES_BY_STAGE[stage] || ALL_LESSON_GRADES
}

export function subjectsFor(stage) {
  // 学段缺失/未识别时回落到高中（与 gradesFor 的口径一致），否则学科下拉为空会导致建班卡住
  return STAGE_SUBJECTS[stage] || STAGE_SUBJECTS['高中']
}

export function classNameExample(stage) {
  return NAME_EXAMPLES[stage] || NAME_EXAMPLES['高中']
}

export function defaultSubject(stage, subject) {
  const options = subjectsFor(stage)
  if (subject && options.includes(subject)) return subject
  return options[0] || ''
}

export function bankSubjects(extra = []) {
  const seen = new Set()
  const out = []
  for (const item of [...BANK_SUBJECTS, ...extra]) {
    if (item && !seen.has(item)) {
      seen.add(item)
      out.push(item)
    }
  }
  return out
}
