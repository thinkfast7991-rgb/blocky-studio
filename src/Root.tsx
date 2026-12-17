import React from "react";
import { Composition } from "remotion";
import { CanvasHost } from "./remotion/CanvasHost";
import { Final, type FinalProps } from "./remotion/Final";
import studyFinal from "../projects/study-is-illegal-right-now/final.json";

const frames = (file: { shots: { frames: number }[] }) => file.shots.reduce((n, s) => n + s.frames, 0);
const SAMPLE = studyFinal as unknown as FinalProps;

const SHEETS: [string, string, number, number, number][] = [
  // id, program, frames, width, height
  ["CastSheet", "sheet.cast", 30, 1280, 720],
  ["FaceSheet", "sheet.faces", 1, 1280, 960],
  ["ClipSheet", "sheet.clips", 40, 1280, 720],
];

export const Root: React.FC = () => (
  <>
    <Composition
      id="Final" component={Final} fps={30} width={720} height={960} durationInFrames={frames(SAMPLE.shots)} defaultProps={SAMPLE}
      calculateMetadata={({ props }) => {
        const s = props.shots as unknown as { shots: { frames: number }[]; width?: number; height?: number };
        return { durationInFrames: frames(s), width: s.width ?? 720, height: s.height ?? 960 };
      }}
    />
    {SHEETS.map(([id, program, n, w, h]) => (
      <Composition key={id} id={id} component={CanvasHost} durationInFrames={n} fps={30} width={w} height={h} defaultProps={{ program }} />
    ))}
  </>
);
