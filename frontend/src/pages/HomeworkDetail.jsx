import React, { useMemo, useState } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'
import {
  ArrowLeft,
  Search,
  Eye,
  Users,
  BarChart3,
  Upload,
  XCircle,
  CheckCircle2,
  Loader2,
  BrainCircuit,
  AlertTriangle,
  ChevronDown,
} from 'lucide-react'
import { useHomeworkDetail, useClassInfo } from '../hooks/useClassHomework'
import { classHomeworkAPI, homeworkAPI, getErrorMessage } from '../utils/api'
import { useToast } from '../components/Toast'
import useAsync from '../hooks/useAsync'
import MathText from '../components/MathText'
import GradeUploadModal from '../components/GradeUploadModal'
import { isBlankText } from '../utils/mathText'
import { Empty, ErrorState, Loading } from '../components/PageState'
import { isGraded, isScorePending, needsReview, scoreLabel } from '../utils/scoreDisplay'

// 名录筛选；工作台卡片跳转时带 ?filter=review|failed|processing|missing
const STATUS_FILTERS = [
  { id: 'all', label: '全部' },
  { id: 'missing', label: '未上传' },
  { id: 'processing', label: '批改中' },
  { id: 'failed', label: '失败' },
  { id: 'pending', label: '待批改' },
  { id: 'graded', label: '已批改' },
  { id: 'review', label: '待复核' },
]

export const isProcessing = (s) => s.status === 'processing' || s.status === 'queued'
export { isGraded, needsReview }
const canStartGrade = (s) => s.uploaded && !isGraded(s) && !isProcessing(s) && s.status !== 'failed'

const matchFilter = (s, filter) => {
  switch (filter) {
    case 'missing': return !s.uploaded && s.in_roster !== false
    case 'pending': return canStartGrade(s)
    case 'processing': return isProcessing(s)
    case 'failed': return s.status === 'failed'
    case 'graded': return isGraded(s)
    case 'review': return needsReview(s)
    default: return true
  }
}

const Badge = ({ className, children }) => (
  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium whitespace-nowrap ${className}`}>
    {children}
  </span>
)

const GradingBadge = ({ student }) => {
  if (!student.uploaded) return <span className="text-sm text-gray-400">-</span>
  if (student.status === 'queued') return <Badge className="bg-gray-100 text-gray-700">排队中</Badge>
  if (student.status === 'processing') {
    return <Badge className="bg-blue-100 text-blue-800"><Loader2 className="h-3 w-3 mr-1 animate-spin" />批改中</Badge>
  }
  if (student.status === 'failed') return <Badge className="bg-red-100 text-red-700">批改失败</Badge>
  if (isGraded(student)) {
    if (student.review_status === 'pending_review') return <Badge className="bg-blue-100 text-blue-800">待复核</Badge>
    if (student.review_status === 'reviewed') return <Badge className="bg-green-100 text-green-800">已复核</Badge>
    return <Badge className="bg-green-100 text-green-800">已批改</Badge>
  }
  return <Badge className="bg-orange-100 text-orange-800">待批改</Badge>
}

const StatCard = ({ label, value, className = 'text-gray-900' }) => (
  <div className="bg-white rounded-xl p-4 border border-gray-200">
    <p className="text-xs text-gray-500">{label}</p>
    <p className={`text-xl font-bold mt-1 ${className}`}>{value}</p>
  </div>
)

// 匿名/未识别姓名的提交确认时，先让老师在班级名单里选真实学生（P0-2）
const AssignStudentModal = ({ target, members, assigning, onPick, onClose }) => {
  const [term, setTerm] = useState('')
  const keyword = term.trim().toLowerCase()
  const list = members.filter(m =>
    !keyword || `${m.display_name || m.name}${m.student_no || ''}`.toLowerCase().includes(keyword))
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/40" onClick={onClose} />
      <div className="relative w-full max-w-md bg-white rounded-xl shadow-xl max-h-[80vh] flex flex-col">
        <div className="p-5 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">这份作业是谁的？</h3>
          <p className="text-sm text-gray-500 mt-1">
            「{target?.display_name || target?.name}」不在班级名单里。选定真实学生后，成绩与错题会并入该学生名下。
          </p>
          <div className="relative mt-3">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              autoFocus
              type="text"
              placeholder="搜索姓名或学号"
              value={term}
              onChange={(e) => setTerm(e.target.value)}
              className="pl-9 pr-3 py-2 w-full border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>
        </div>
        <div className="overflow-y-auto divide-y divide-gray-100">
          {list.map(m => (
            <button
              key={m.member_id}
              type="button"
              disabled={assigning || m.uploaded}
              onClick={() => onPick(m)}
              className="w-full px-5 py-3 flex items-center justify-between gap-3 text-left hover:bg-blue-50 disabled:opacity-50 disabled:hover:bg-transparent"
            >
              <span className="min-w-0">
                <span className="block text-sm font-medium text-gray-900 truncate">{m.display_name || m.name}</span>
                {m.student_no && <span className="block text-xs text-gray-400">学号 {m.student_no}</span>}
              </span>
              {m.uploaded
                ? <span className="text-xs text-gray-400 shrink-0">已有一份提交</span>
                : <span className="text-xs text-blue-600 shrink-0">{assigning ? '指派中…' : '指派给 TA'}</span>}
            </button>
          ))}
          {list.length === 0 && (
            <p className="p-6 text-center text-sm text-gray-400">没有匹配的学生</p>
          )}
        </div>
        <div className="p-4 border-t border-gray-200 flex justify-end">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 border border-gray-300 rounded-lg text-sm text-gray-600 hover:bg-gray-50"
          >
            取消
          </button>
        </div>
      </div>
    </div>
  )
}

const HomeworkDetail = () => {
  const { classId, homeworkId } = useParams()
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const { addToast } = useToast()
  const [searchTerm, setSearchTerm] = useState('')
  const [confirmingId, setConfirmingId] = useState(null)
  const [assignTarget, setAssignTarget] = useState(null)
  const [assigning, setAssigning] = useState(false)
  // 学情分析：知识点维度展开视图
  const [expandedKp, setExpandedKp] = useState(null)
  const statusFilter = STATUS_FILTERS.some(f => f.id === searchParams.get('filter')) ? searchParams.get('filter') : 'all'

  const { homework, students, loading, error, reload } = useHomeworkDetail(classId, homeworkId)
  const { info } = useClassInfo(classId)
  const gradedTotal = students.filter(isGraded).length
  const analysis = useAsync(() => classHomeworkAPI.getAnalysis(classId, homeworkId), [classId, homeworkId, gradedTotal])

  const stats = useMemo(() => {
    // 统计口径与作业看板一致：只算花名册里的真实学生；幽灵条目（未归属的提交）不计入
    const roster = students.filter(s => s.in_roster !== false)
    const ghosts = students.filter(s => s.in_roster === false)
    const uploaded = roster.filter(s => s.uploaded).length
    const missing = roster.length - uploaded
    const graded = students.filter(s => isGraded(s) && !isScorePending(s))
    const processing = students.filter(isProcessing).length
    const failed = students.filter(s => s.status === 'failed').length
    const avgScore = graded.length
      ? Math.round((graded.reduce((a, s) => a + s.score, 0) / graded.length) * 10) / 10
      : null
    const pendingReview = students.filter(needsReview)
    const reviewable = pendingReview.filter(s => !isScorePending(s))
    const reviewAvg = reviewable.length
      ? Math.round((reviewable.reduce((a, s) => a + s.score, 0) / reviewable.length) * 10) / 10
      : null
    return {
      uploaded, missing, graded: graded.length, processing, failed, avgScore, total: roster.length,
      pendingReview: pendingReview.length, reviewAvg, ghosts: ghosts.length,
    }
  }, [students])

  const filteredStudents = useMemo(() => {
    const term = searchTerm.trim().toLowerCase()
    return students.filter(s => {
      const text = `${s.display_name || s.name}${s.student_no || ''}`.toLowerCase()
      return (!term || text.includes(term)) && matchFilter(s, statusFilter)
    })
  }, [students, searchTerm, statusFilter])

  const setFilter = (id) => {
    const next = new URLSearchParams(searchParams)
    if (id === 'all') next.delete('filter')
    else next.set('filter', id)
    setSearchParams(next, { replace: true })
  }

  const [uploadCtx, setUploadCtx] = useState(null) // null=关闭；{}=仅作业上下文；{memberId,...}=指定学生

  const goUpload = (student) => {
    // 不跳转批改页：直接在本页弹窗内完成上传与批改（与 /grader 同一管线）
    setUploadCtx({
      memberId: student?.member_id,
      submissionId: student?.submission_id,
      studentName: student?.name,
    })
  }

  const viewResult = (student) => {
    const qs = searchParams.toString()
    navigate(`/tasks/sub-${student.submission_id}`, {
      state: { from: `/class/${classId}/homework/${homeworkId}${qs ? `?${qs}` : ''}` },
    })
  }

  const confirmReview = async (student) => {
    if (!student.submission_id) return
    // 不在花名册的提交不能直接确认，必须先指派给真实学生（P0-2）
    if (student.in_roster === false) {
      setAssignTarget(student)
      return
    }
    setConfirmingId(student.submission_id)
    try {
      await homeworkAPI.markReviewed(student.submission_id)
      addToast('已确认这份批改', 'success')
      reload()
    } catch (err) {
      addToast(getErrorMessage(err, '确认失败'), 'error')
    } finally {
      setConfirmingId(null)
    }
  }

  const assignToMember = async (member) => {
    if (!assignTarget?.submission_id || assigning) return
    setAssigning(true)
    try {
      await homeworkAPI.assignStudent(assignTarget.submission_id, member.member_id)
      addToast(`已并入 ${member.display_name || member.name} 名下`, 'success')
      setAssignTarget(null)
      reload()
    } catch (err) {
      addToast(getErrorMessage(err, '指派失败'), 'error')
    } finally {
      setAssigning(false)
    }
  }

  const rosterMembers = useMemo(
    () => students.filter(s => s.in_roster !== false && s.member_id),
    [students],
  )

  const onReviewFilter = statusFilter === 'review'

  if (loading && !homework) {
    return <div className="p-6"><Loading text="正在加载作业…" /></div>
  }

  if (error || !homework) {
    const notFound = error?.response?.status === 404
    return (
      <div className="p-6">
        {notFound ? (
          <Empty
            title="作业不存在或已被删除"
            action={{ label: '返回作业看板', onClick: () => navigate(`/class/${classId}/homework`) }}
          />
        ) : (
          <ErrorState error={error} onRetry={() => reload()} />
        )}
      </div>
    )
  }

  return (
    <div className="p-4 sm:p-6 space-y-6">
      <div className="flex items-start gap-3 flex-wrap">
        <button
          onClick={() => navigate(`/class/${classId}/homework`)}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          aria-label="返回作业看板"
        >
          <ArrowLeft className="h-5 w-5 text-gray-600" />
        </button>
        <div className="flex-1 min-w-0">
          <h1 className="text-xl font-bold text-gray-900">{homework.title}</h1>
          <p className="text-sm text-gray-500 mt-1">
            {info.name}{info.name ? ' · ' : ''}布置 {homework.date} · 截止 {homework.deadline}
          </p>
        </div>
        <button
          onClick={() => goUpload(null)}
          className="inline-flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700"
        >
          <Upload className="h-4 w-4 mr-2" />
          上传作业
        </button>
      </div>

      {!homework.hasReferenceAnswer && (
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 flex items-start gap-2 text-sm text-amber-800">
          <AlertTriangle className="h-4 w-4 mt-0.5 flex-shrink-0" />
          <span>这次作业没有参考答案，AI 将自行解题判分，准确率会下降。</span>
        </div>
      )}

      {homework.description && (
        <div className="bg-gray-50 border border-gray-200 rounded-xl p-4">
          <p className="text-sm text-gray-700">{homework.description}</p>
        </div>
      )}

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        <StatCard label="已上传" value={`${stats.uploaded}/${stats.total}`} className="text-green-600" />
        <StatCard label="未上传" value={stats.missing} className="text-gray-700" />
        <StatCard label="批改中" value={stats.processing} className="text-blue-600" />
        <StatCard label="批改失败" value={stats.failed} className={stats.failed ? 'text-red-600' : 'text-gray-700'} />
        {onReviewFilter ? (
          <StatCard label="待复核" value={stats.pendingReview} className="text-blue-600" />
        ) : (
          <StatCard label="已批改" value={stats.graded} className="text-blue-600" />
        )}
        <StatCard label="平均分" value={(onReviewFilter ? stats.reviewAvg : stats.avgScore) ?? '-'} className="text-purple-600" />
      </div>

      <div className="bg-white rounded-xl border border-gray-200">
        <div className="p-4 sm:p-5 border-b border-gray-200">
          <div className="flex items-center justify-between flex-wrap gap-3">
            <div className="flex items-center space-x-2">
              <Users className="h-5 w-5 text-gray-500" />
              <h3 className="text-lg font-semibold text-gray-900">学生名录</h3>
              <span className="text-sm text-gray-400">{stats.total} 人</span>
              {stats.ghosts > 0 && (
                <span className="px-2 py-0.5 bg-amber-50 text-amber-700 text-xs rounded-full whitespace-nowrap">
                  +{stats.ghosts} 份待指派
                </span>
              )}
            </div>
            <div className="flex items-center gap-3 flex-wrap">
              <div className="flex flex-wrap gap-1 bg-gray-100 rounded-lg p-1">
                {STATUS_FILTERS.map(f => (
                  <button
                    key={f.id}
                    onClick={() => setFilter(f.id)}
                    className={`px-3 py-1 rounded-md text-xs font-medium transition-all ${
                      statusFilter === f.id ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-700'
                    }`}
                  >
                    {f.label}
                  </button>
                ))}
              </div>
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
                <input
                  type="text"
                  placeholder="搜索姓名或学号"
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-9 pr-3 py-2 w-44 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                />
              </div>
            </div>
          </div>
        </div>
        {students.length === 0 ? (
          <Empty
            compact
            title="班级里还没有学生"
            desc="先导入学生名单，再上传作业"
            action={{ label: '去导入学生', onClick: () => navigate(`/class/${classId}/members`) }}
          />
        ) : (
          <>
          <div className="md:hidden divide-y divide-gray-100">
            {filteredStudents.map((student) => (
              <div key={`card-${student.member_id || 'x'}-${student.submission_id || student.id}`} className="p-4 space-y-2">
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <div className="text-sm font-medium text-gray-900">{student.display_name || student.name}</div>
                    <div className="mt-1"><GradingBadge student={student} /></div>
                  </div>
                  <div className="text-sm font-medium text-gray-900 shrink-0">
                    {scoreLabel(student)}
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  {canStartGrade(student) && (
                    <button
                      onClick={() => goUpload(student)}
                      className="text-blue-600 hover:text-blue-800 text-sm inline-flex items-center"
                    >
                      <Upload className="h-3.5 w-3.5 mr-1" />
                      去批改
                    </button>
                  )}
                  {student.submission_id && (isGraded(student) || student.status === 'failed') && (
                    <button
                      onClick={() => viewResult(student)}
                      className="text-blue-600 hover:text-blue-800 text-sm inline-flex items-center"
                    >
                      <Eye className="h-3.5 w-3.5 mr-1" />
                      查看
                    </button>
                  )}
                  {needsReview(student) && (
                    <button
                      onClick={() => confirmReview(student)}
                      disabled={confirmingId === student.submission_id}
                      className="text-sm text-blue-700 hover:text-blue-900 disabled:opacity-50"
                    >
                      {confirmingId === student.submission_id ? '确认中…' : (student.in_roster === false ? '确认并指派' : '确认复核')}
                    </button>
                  )}
                  {student.in_roster === false && isGraded(student) && (
                    <button
                      onClick={() => setAssignTarget(student)}
                      className="text-sm text-amber-700 hover:text-amber-900"
                    >
                      指派给学生
                    </button>
                  )}
                </div>
              </div>
            ))}
            {filteredStudents.length === 0 && (
              <div className="p-8 text-center text-gray-400 text-sm">没有符合条件的学生</div>
            )}
          </div>
          <div className="hidden md:block overflow-x-auto">
            <table className="w-full min-w-[760px]">
              <thead>
                <tr className="bg-gray-50">
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 whitespace-nowrap">学生</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 whitespace-nowrap">上传</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 whitespace-nowrap">上传时间</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 whitespace-nowrap">批改状态</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 whitespace-nowrap">得分</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 whitespace-nowrap">错题数</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 whitespace-nowrap">操作</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {filteredStudents.map((student) => (
                  <tr key={`${student.member_id || 'x'}-${student.submission_id || student.id}`} className="hover:bg-gray-50">
                    <td className="px-4 py-3">
                      <div className="text-sm font-medium text-gray-900">{student.display_name || student.name}</div>
                      <div className="text-xs text-gray-400">
                        {student.in_roster === false ? '不在当前名单中' : (student.student_no ? `学号 ${student.student_no}` : '')}
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      {student.uploaded
                        ? <Badge className="bg-green-50 text-green-700">已上传 {student.fileCount} 个文件</Badge>
                        : <Badge className="bg-gray-100 text-gray-500">未上传</Badge>}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-500 whitespace-nowrap">{student.submitTime || '-'}</td>
                    <td className="px-4 py-3">
                      <GradingBadge student={student} />
                      {isProcessing(student) && student.progressStage && (
                        <p className="text-[11px] text-blue-500 mt-1">{student.progressStage}</p>
                      )}
                      {student.status === 'failed' && student.errorMessage && (
                        <p className="text-[11px] text-red-500 mt-1 max-w-[220px]" title={student.errorMessage}>
                          {student.errorMessage}
                        </p>
                      )}
                    </td>
                    <td className="px-4 py-3 text-sm font-medium text-gray-900">
                      {scoreLabel(student)}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-500">
                      {isGraded(student) && !isScorePending(student) ? student.wrongCount : '-'}
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex items-center space-x-3 whitespace-nowrap">
                        {canStartGrade(student) && (
                          <button
                            onClick={() => goUpload(student)}
                            className="text-blue-600 hover:text-blue-800 text-sm inline-flex items-center"
                          >
                            <Upload className="h-3.5 w-3.5 mr-1" />
                            去批改
                          </button>
                        )}
                        {student.submission_id && (isGraded(student) || student.status === 'failed') && (
                          <button
                            onClick={() => viewResult(student)}
                            className="text-blue-600 hover:text-blue-800 text-sm inline-flex items-center"
                          >
                            <Eye className="h-3.5 w-3.5 mr-1" />
                            查看
                          </button>
                        )}
                        {needsReview(student) && (
                          <button
                            onClick={() => confirmReview(student)}
                            disabled={confirmingId === student.submission_id}
                            className="text-sm text-blue-700 hover:text-blue-900 disabled:opacity-50"
                          >
                            {confirmingId === student.submission_id ? '确认中…' : (student.in_roster === false ? '确认并指派' : '确认复核')}
                          </button>
                        )}
                        {student.in_roster === false && isGraded(student) && (
                          <button
                            onClick={() => setAssignTarget(student)}
                            className="text-sm text-amber-700 hover:text-amber-900"
                          >
                            指派给学生
                          </button>
                        )}
                        {!isProcessing(student) && student.in_roster !== false && (
                          <button
                            onClick={() => goUpload(student)}
                            className={`text-sm inline-flex items-center ${student.uploaded ? 'text-gray-500 hover:text-gray-800' : 'text-blue-600 hover:text-blue-800'}`}
                          >
                            <Upload className="h-3.5 w-3.5 mr-1" />
                            {student.uploaded ? '重新上传' : '上传'}
                          </button>
                        )}
                        {isProcessing(student) && <span className="text-sm text-gray-400">处理中</span>}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {filteredStudents.length === 0 && (
              <div className="p-8 text-center text-gray-400 text-sm">没有符合条件的学生</div>
            )}
          </div>
          </>
        )}
      </div>

      <div className="bg-white rounded-xl border border-gray-200">
        <div className="p-4 sm:p-5 border-b border-gray-200 flex items-center space-x-2 flex-wrap">
          <BrainCircuit className="h-5 w-5 text-purple-500" />
          <h3 className="text-lg font-semibold text-gray-900">知识点掌握度</h3>
          {analysis.data && analysis.data.knowledge_points?.length > 0 && (
            <span className="text-sm text-gray-400">按掌握度从低到高，基于 {analysis.data.analyzed_count} 份已批改作业</span>
          )}
        </div>
        {analysis.loading && !analysis.data ? (
          <Loading variant="skeleton" rows={3} className="p-5" />
        ) : analysis.error ? (
          <ErrorState error={analysis.error} onRetry={() => analysis.reload()} compact />
        ) : analysis.data && analysis.data.knowledge_points?.length > 0 ? (
          <div className="p-4 sm:p-5 space-y-3">
            {(() => {
              const kps = analysis.data.knowledge_points
              // 样本太少时不下「薄弱/良好」结论，只展示事实数据
              const lowSample = (analysis.data.analyzed_count || 0) < 5
              const weakKps = lowSample ? [] : kps.filter(kp => kp.correct_rate < 60)
              // 全对且只有 1 题的知识点合并成 chips，把屏幕留给需要关注的项
              const isPerfectSingle = (kp) => kp.correct_rate === 100 && (kp.questions || []).length <= 1
              const perfectSingles = kps.filter(isPerfectSingle)
              const useChips = perfectSingles.length >= 3
              const cardKps = useChips ? kps.filter(kp => !isPerfectSingle(kp)) : kps
              const openKp = expandedKp ?? cardKps[0]?.knowledge_point ?? null
              const kpLevel = (r) => lowSample
                ? { label: '样本不足', cls: 'bg-gray-100 text-gray-500', bar: 'bg-gray-300', text: 'text-gray-500' }
                : r < 60
                ? { label: '薄弱', cls: 'bg-red-100 text-red-700', bar: 'bg-red-500', text: 'text-red-600' }
                : r < 85
                ? { label: '待巩固', cls: 'bg-orange-100 text-orange-700', bar: 'bg-orange-500', text: 'text-orange-600' }
                : { label: '良好', cls: 'bg-green-100 text-green-700', bar: 'bg-green-500', text: 'text-green-600' }
              return (
                <>
                  {weakKps.length > 0 && (
                    <div className="flex items-start gap-2 flex-wrap rounded-lg bg-red-50 border border-red-100 px-3 py-2.5">
                      <span className="text-xs font-medium text-red-700 shrink-0 pt-0.5">薄弱知识点：</span>
                      {weakKps.slice(0, 6).map(kp => (
                        <span key={kp.knowledge_point} className="text-xs text-red-700 bg-red-100 rounded-full px-2.5 py-0.5">
                          {kp.knowledge_point}（{kp.correct_rate}%）
                        </span>
                      ))}
                      {weakKps.length > 6 && <span className="text-xs text-red-400 pt-0.5">等 {weakKps.length} 个</span>}
                    </div>
                  )}
                  {cardKps.map((kp) => {
                    const level = kpLevel(kp.correct_rate)
                    const isOpen = kp.knowledge_point === openKp
                    const qs = [...(kp.questions || [])].sort((a, b) => a.question_number - b.question_number)
                    return (
                      <div key={kp.knowledge_point} className="rounded-lg border border-gray-200">
                        <button
                          type="button"
                          onClick={() => setExpandedKp(isOpen ? null : kp.knowledge_point)}
                          className="w-full text-left p-3 sm:p-4 space-y-2 hover:bg-gray-50 transition-colors"
                        >
                          <div className="flex items-center justify-between gap-3">
                            <div className="flex items-center gap-2 min-w-0">
                              <span className="text-sm font-medium text-gray-800 truncate">{kp.knowledge_point}</span>
                              <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium shrink-0 ${level.cls}`}>
                                {level.label}
                              </span>
                            </div>
                            <div className="flex items-center gap-3 shrink-0">
                              <span className={`text-sm font-medium ${level.text}`}>{kp.correct_rate}%</span>
                              <ChevronDown className={`h-4 w-4 text-gray-400 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
                            </div>
                          </div>
                          <div className="flex items-center gap-3">
                            <div className="flex-1 bg-gray-100 rounded-full h-2 overflow-hidden">
                              <div className={`h-full rounded-full ${level.bar}`} style={{ width: `${kp.correct_rate}%` }} />
                            </div>
                            <span className="text-xs text-gray-400 whitespace-nowrap">
                              {qs.length} 题 · 答错 {kp.wrong}/{kp.total} 人次
                            </span>
                          </div>
                        </button>
                        {isOpen && (
                          <div className="border-t border-gray-100 px-3 sm:px-4 py-3 space-y-3 bg-gray-50/50">
                            {qs.map((q) => {
                              const qTone = q.correct_rate >= 70
                                ? { icon: CheckCircle2, iconCls: 'text-green-500', textCls: 'text-green-600' }
                                : q.correct_rate >= 50
                                ? { icon: AlertTriangle, iconCls: 'text-orange-500', textCls: 'text-orange-600' }
                                : { icon: XCircle, iconCls: 'text-red-500', textCls: 'text-red-600' }
                              const QToneIcon = qTone.icon
                              return (
                                <div key={q.question_number} className="flex items-start gap-2.5">
                                  <QToneIcon className={`h-4 w-4 mt-0.5 shrink-0 ${qTone.iconCls}`} />
                                  <div className="min-w-0 flex-1 space-y-1">
                                    <div className="flex items-start justify-between gap-3">
                                      <p className="text-sm text-gray-700 min-w-0">
                                        <span className="font-medium mr-1.5">第 {q.question_number} 题</span>
                                        {!isBlankText(q.question_text) && (
                                          <MathText text={q.question_text} className="text-gray-500 font-normal" />
                                        )}
                                      </p>
                                      <span className={`text-xs shrink-0 pt-0.5 ${qTone.textCls}`}>
                                        正确率 {q.correct_rate}%（{q.correct}/{q.total}）
                                      </span>
                                    </div>
                                    {q.wrong_students.length > 0 && (
                                      <p className="text-xs text-gray-500">
                                        做错 {q.wrong_students.length} 人：{q.wrong_students.slice(0, 12).join('、')}
                                        {q.wrong_students.length > 12 ? ' 等' : ''}
                                      </p>
                                    )}
                                  </div>
                                </div>
                              )
                            })}
                          </div>
                        )}
                      </div>
                    )
                  })}
                  {useChips && (
                    <div className="rounded-lg border border-gray-200 p-3 sm:p-4">
                      <p className="text-xs text-gray-400 mb-2">全部答对的知识点（{perfectSingles.length} 个）</p>
                      <div className="flex flex-wrap gap-2">
                        {perfectSingles.map(kp => (
                          <span
                            key={kp.knowledge_point}
                            className="inline-flex items-center gap-1 text-xs text-green-700 bg-green-50 border border-green-100 rounded-full px-2.5 py-1"
                          >
                            <CheckCircle2 className="h-3 w-3" />
                            {kp.knowledge_point}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </>
              )
            })()}
          </div>
        ) : (
          <Empty
            compact
            icon={BarChart3}
            title="还没有知识点数据"
            desc="批改结果带知识点标注的作业会按掌握度排序展示，点开知识点能看到每道题和做错的学生"
          />
        )}
      </div>

      {stats.failed > 0 && statusFilter !== 'failed' && (
        <button
          onClick={() => setFilter('failed')}
          className="w-full text-left bg-red-50 border border-red-200 rounded-xl p-4 text-sm text-red-700 flex items-center gap-2"
        >
          <XCircle className="h-4 w-4" />
          有 {stats.failed} 份作业批改失败（不计入成绩），点击查看并重新上传
        </button>
      )}

      {assignTarget && (
        <AssignStudentModal
          target={assignTarget}
          members={rosterMembers}
          assigning={assigning}
          onPick={assignToMember}
          onClose={() => { if (!assigning) setAssignTarget(null) }}
        />
      )}

      {uploadCtx && (
        <GradeUploadModal
          classId={classId}
          homeworkId={homeworkId}
          assignmentId={homework.assignment_id}
          memberId={uploadCtx.memberId}
          submissionId={uploadCtx.submissionId}
          studentName={uploadCtx.studentName}
          homeworkTitle={homework.title}
          members={rosterMembers}
          onClose={() => setUploadCtx(null)}
          onDone={() => reload(true)}
        />
      )}
    </div>
  )
}

export default HomeworkDetail
