import { Check, X } from 'lucide-react';
import type { ApprovalCard } from '../api/client';

interface Props {
  approval: ApprovalCard | null;
  onApprove: () => void;
  onReject: () => void;
}

export function ApprovalModal({ approval, onApprove, onReject }: Props) {
  if (!approval) return null;
  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="Approval required">
      <section className="approval-card">
        <div className="panel-heading">
          <span>Approval</span>
          <strong>{approval.risk_level}</strong>
        </div>
        <dl>
          <dt>Operation</dt><dd>{approval.operation}</dd>
          <dt>Target</dt><dd>{approval.target}</dd>
          <dt>Files</dt><dd>{approval.files_affected.join(', ') || 'None'}</dd>
          <dt>Destructive</dt><dd>{String(approval.destructive)}</dd>
          <dt>Local mutation</dt><dd>{String(approval.local_mutation)}</dd>
          <dt>External mutation</dt><dd>{String(approval.external_mutation)}</dd>
          <dt>Preview</dt><dd>{approval.command_or_action_preview}</dd>
          <dt>Rollback</dt><dd>{approval.rollback_plan}</dd>
        </dl>
        <div className="approval-actions">
          <button type="button" onClick={onReject} title="Reject"><X size={18} /> Reject</button>
          <button type="button" onClick={onApprove} title="Approve"><Check size={18} /> Approve</button>
        </div>
      </section>
    </div>
  );
}
