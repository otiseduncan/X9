import type { AvatarState } from '../api/client';

const assetForState: Record<AvatarState, string> = {
  idle: '/assets/xoduz-idle.mp4',
  listening: '/assets/xoduz-thinking.mp4',
  thinking: '/assets/xoduz-thinking.mp4',
  speaking: '/assets/xoduz-speaking.mp4',
  error: '/assets/xoduz-idle.mp4'
};

export function AvatarPanel({ state, diagnostic }: { state: AvatarState; diagnostic: string }) {
  return (
    <section className="panel avatar-panel" aria-label="Avatar and voice">
      <div className="panel-heading">
        <span>Avatar</span>
        <strong>{state}</strong>
      </div>
      <video className="avatar-video" src={assetForState[state]} autoPlay muted loop playsInline aria-label={`XV9 avatar ${state}`} />
      <p className="diagnostic">{diagnostic}</p>
    </section>
  );
}
