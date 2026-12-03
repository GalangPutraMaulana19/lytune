import React from "react";
import { Composition } from "remotion";
import { LyricVideo } from "./LyricVideo";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="LyricReels"
        component={LyricVideo}
        durationInFrames={1800}
        fps={60}
        width={1080}
        height={1920}
      />
      <Composition
        id="LyricWide"
        component={LyricVideo}
        durationInFrames={1800}
        fps={60}
        width={1920}
        height={1080}
      />
      <Composition
        id="LyricSquare"
        component={LyricVideo}
        durationInFrames={1800}
        fps={60}
        width={1080}
        height={1080}
      />
    </>
  );
};
