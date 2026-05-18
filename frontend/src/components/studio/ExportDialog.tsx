import {useEffect, useState} from 'react';
import {Dialog} from '../ui/Dialog';
import {Button} from '../ui/Button';
import {getJob, submitExport} from '../../api/export';
import {useProjectStore} from '../../store/useProjectStore';

export function ExportDialog({projectId, open, onClose}: {projectId: string; open: boolean; onClose: () => void}) {
  const [jobId, setJobId] = useState<string | null>(null);
  const [job, setJob] = useState<any>(null);
  const saveNow = useProjectStore((state) => state.saveNow);

  useEffect(() => {
    if (!jobId) return;
    const timer = window.setInterval(() => {
      getJob(jobId).then(setJob).catch(console.error);
    }, 5000);
    getJob(jobId).then(setJob).catch(console.error);
    return () => window.clearInterval(timer);
  }, [jobId]);

  return (
    <Dialog open={open}>
      <div className="space-y-4">
        <div>
          <h2 className="text-2xl font-black">导出视频</h2>
          <p className="mt-2 text-sm leading-6 text-white/55">导出阶段会把所有分镜物化为 HyperFrames composition，并一次性渲染 MP4。</p>
        </div>
        {job ? (
          <div className="rounded-2xl bg-black/30 p-4">
            <div className="mb-2 flex justify-between text-sm"><span>{job.status}</span><span>{job.progress}%</span></div>
            <div className="h-2 rounded-full bg-white/10"><div className="h-2 rounded-full bg-[var(--accent)]" style={{width: `${job.progress}%`}} /></div>
            <pre className="mt-4 max-h-44 overflow-auto whitespace-pre-wrap text-xs text-white/50">{job.log_tail || job.message}</pre>
            {job.output_path ? <a className="mt-3 block text-sm font-bold text-[var(--accent)]" href={job.output_path}>打开导出文件</a> : null}
          </div>
        ) : null}
        <div className="flex justify-end gap-2">
          <Button onClick={onClose}>关闭</Button>
          <Button onClick={() => saveNow().then(() => submitExport(projectId)).then((res) => setJobId(res.job_id)).catch((error) => setJob({status: 'failed', progress: 0, message: error.response?.data?.message ?? '导出提交失败', log_tail: error.response?.data?.detail ?? ''}))} disabled={Boolean(jobId)}>开始导出</Button>
        </div>
      </div>
    </Dialog>
  );
}
