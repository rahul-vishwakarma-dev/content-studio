import React from 'react';
import { Composition, Still } from 'remotion';
import { Video, CoverCard, EpProps } from './Video';

const blank: EpProps = { dur: 5, shots: [{ img: '00', a: 0, b: 5, zoom: [1.1, 1.2], pan: [0, 0] }], captions: [], cover: { q: 'कभी सोचा?', img: '00' }, coverHold: 0.7 };
export const Root: React.FC = () => <>
  <Composition id="Short" component={Video} fps={30} width={1080} height={1920} durationInFrames={150} defaultProps={blank}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.ceil(props.dur * 30) })} />
  <Still id="Cover" component={(p: EpProps) => <CoverCard q={p.cover.q} img={p.cover.img} />} width={1080} height={1920} defaultProps={blank} />
</>;
