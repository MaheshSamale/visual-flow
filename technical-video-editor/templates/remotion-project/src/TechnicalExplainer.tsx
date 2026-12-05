import React from 'react';
import {
  AbsoluteFill,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
} from 'remotion';

export type ExplainerScene = {
  id: string;
  startFrame: number;
  durationFrames: number;
  eyebrow: string;
  title: string;
  body: string;
  codeLines: string[];
  steps: string[];
  caption: string;
  captionCues?: Array<{startFrame: number; endFrame: number; text: string}>;
};

export type ExplainerProps = {
  width: number;
  height: number;
  fps: number;
  presenterVideo: string;
  presenterPosition: string;
  scenes: ExplainerScene[];
};

const colors = {
  ink: '#10131B',
  panel: 'rgba(16, 19, 27, 0.88)',
  text: '#F5F7FC',
  muted: '#C4CCDA',
  mint: '#9CF2D0',
  lavender: '#A8B8FF',
};

const SceneCard: React.FC<{scene: ExplainerScene}> = ({scene}) => {
  const frame = useCurrentFrame();
  const activeCaption = scene.captionCues?.find((cue) => frame >= cue.startFrame && frame < cue.endFrame)?.text ?? scene.caption;
  const fadeFrames = Math.min(12, Math.floor(scene.durationFrames / 2));
  const opacity = fadeFrames < 1 ? 1 : interpolate(
    frame,
    [0, fadeFrames, scene.durationFrames - fadeFrames, scene.durationFrames],
    [0, 1, 1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'},
  );
  const rise = interpolate(frame, [0, 14], [28, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', padding: 76, opacity}}>
      <div style={{transform: `translateY(${rise}px)`, paddingBottom: 92}}>
        <div style={{color: colors.mint, fontSize: 24, fontWeight: 700, letterSpacing: 5}}>{scene.eyebrow}</div>
        <h1 style={{maxWidth: 850, margin: '22px 0', color: colors.text, fontSize: 86, lineHeight: 1.02, letterSpacing: -4}}>{scene.title}</h1>
        <p style={{maxWidth: 820, color: colors.muted, fontSize: 34, lineHeight: 1.35}}>{scene.body}</p>

        {scene.codeLines.length > 0 && (
          <div style={{marginTop: 34, padding: '24px 28px', border: '1px solid rgba(255,255,255,.15)', borderRadius: 18, background: colors.panel}}>
            {scene.codeLines.map((line, index) => (
              <div key={`${scene.id}-line-${index}`} style={{color: index === 0 ? colors.lavender : colors.text, fontFamily: 'ui-monospace, SFMono-Regular, Menlo, monospace', fontSize: 27, lineHeight: 1.65, overflowWrap: 'anywhere'}}>{line || ' '}</div>
            ))}
          </div>
        )}

        {scene.steps.length > 0 && (
          <div style={{display: 'flex', alignItems: 'center', gap: 14, marginTop: 24}}>
            {scene.steps.map((step, index) => (
              <React.Fragment key={`${scene.id}-step-${index}`}>
                {index > 0 && <span aria-hidden="true" style={{color: colors.mint, fontSize: 25}}>→</span>}
                <span style={{padding: '10px 16px', border: `1px solid ${index === scene.steps.length - 1 ? colors.mint : colors.lavender}`, borderRadius: 12, color: colors.text, fontSize: 23}}>{step}</span>
              </React.Fragment>
            ))}
          </div>
        )}
      </div>
      {activeCaption && (
        <div style={{position: 'absolute', right: 76, bottom: 28, left: 76, padding: '12px 16px', borderRadius: 10, background: 'rgba(0,0,0,.82)', color: colors.text, textAlign: 'center', fontSize: 26}}>
          {activeCaption}
        </div>
      )}
    </AbsoluteFill>
  );
};

export const TechnicalExplainer: React.FC<ExplainerProps> = ({presenterVideo, presenterPosition, scenes}) => (
  <AbsoluteFill style={{backgroundColor: colors.ink, color: colors.text, fontFamily: 'Inter, system-ui, sans-serif'}}>
    {presenterVideo ? (
      <OffthreadVideo
        src={staticFile(presenterVideo)}
        volume={1}
        style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', objectPosition: presenterPosition}}
      />
    ) : null}
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(16,19,27,.12) 0%, rgba(16,19,27,.38) 36%, rgba(16,19,27,.94) 100%)'}} />
    {scenes.map((scene) => (
      <Sequence key={scene.id} from={scene.startFrame} durationInFrames={scene.durationFrames} name={scene.id}>
        <SceneCard scene={scene} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
