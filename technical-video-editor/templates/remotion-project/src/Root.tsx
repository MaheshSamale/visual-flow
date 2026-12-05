import type {FC} from 'react';
import {Composition} from 'remotion';
import {TechnicalExplainer, type ExplainerProps} from './TechnicalExplainer';

const defaultProps: ExplainerProps = {
  width: 1080,
  height: 1920,
  fps: 30,
  presenterVideo: '',
  presenterPosition: '50% 30%',
  scenes: [
    {
      id: 'S01',
      startFrame: 0,
      durationFrames: 150,
      eyebrow: 'THE REQUEST',
      title: 'Start with one clear idea.',
      body: 'Replace this sample with a verified teaching point from the approved storyboard.',
      codeLines: ['const result = await operation();'],
      steps: ['Input', 'Process', 'Output'],
      caption: '',
    },
    {
      id: 'S02',
      startFrame: 150,
      durationFrames: 150,
      eyebrow: 'THE DETAIL',
      title: 'Show only what matters.',
      body: 'Keep code, interface details, and claims grounded in supplied or verified material.',
      codeLines: ['// Replace with approved code', 'const value = await load();'],
      steps: ['Observe', 'Explain', 'Verify'],
      caption: '',
    },
  ],
};

const getDuration = (props: ExplainerProps) => Math.max(
  1,
  ...props.scenes.map((scene) => scene.startFrame + scene.durationFrames),
);

export const Root: FC = () => (
  <Composition
    id="TechnicalExplainer"
    component={TechnicalExplainer}
    width={defaultProps.width}
    height={defaultProps.height}
    fps={defaultProps.fps}
    durationInFrames={getDuration(defaultProps)}
    calculateMetadata={({props}) => {
      const project = props as ExplainerProps;
      return {
        durationInFrames: getDuration(project),
        width: project.width,
        height: project.height,
        fps: project.fps,
      };
    }}
    defaultProps={defaultProps}
  />
);
