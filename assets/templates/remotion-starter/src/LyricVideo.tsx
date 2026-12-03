import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  Audio,
  continueRender,
  delayRender,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

interface WordToken {
  text: string;
  start: number;
  end: number;
  emphasis?: boolean;
}

interface LyricLine {
  index: number;
  start: number;
  end: number;
  text: string;
  is_instrumental?: boolean;
  words: WordToken[];
}

interface SongManifest {
  track: {
    title: string;
    artist: string;
    audio_file: string;
    duration_sec: number;
    clip_start?: number;
    clip_end?: number;
  };
  audio_analysis: {
    bpm: number;
    beats: number[];
    energy_envelope: { t: number; e: number }[];
  };
  art_direction: {
    theme: string;
    palette: {
      bg: string;
      surface: string;
      text: string;
      accent: string;
      secondary_accent?: string;
      muted: string;
    };
    typography: {
      primary_font: string;
      accent_font: string;
      weight: number;
    };
    motion: {
      beat_pulse: number;
    };
  };
  lyrics: LyricLine[];
}

export const LyricVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const [manifest, setManifest] = useState<SongManifest | null>(null);
  const [handle] = useState(() => delayRender("Load song_manifest.json"));

  useEffect(() => {
    fetch(staticFile("song_manifest.json"))
      .then((r) => r.json())
      .then((data) => {
        setManifest(data);
        continueRender(handle);
      })
      .catch(() => continueRender(handle));
  }, [handle]);

  if (!manifest) return null;

  const clipStart = manifest.track.clip_start || 0;
  const t = clipStart + frame / fps;
  const { palette, typography, motion } = manifest.art_direction;

  const beats = manifest.audio_analysis.beats || [];
  let lastBeat = -10;
  for (const b of beats) {
    if (b <= t) lastBeat = b;
    else break;
  }
  const dt = t - lastBeat;
  const beatPulse = dt >= 0 && dt < 0.4 ? Math.exp(-dt * 9.5) : 0;
  const scale = 1 + beatPulse * (motion.beat_pulse || 0.06);

  const activeLine = manifest.lyrics.find((l) => t >= l.start && t <= l.end);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: palette.bg,
        color: palette.text,
        fontFamily: typography.primary_font,
        justifyContent: "space-between",
        padding: "140px 80px 220px",
        transform: `scale(${scale})`,
      }}
    >
      <Audio src={staticFile(manifest.track.audio_file)} startFrom={Math.round(clipStart * fps)} />

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <div style={{ fontSize: 28, fontWeight: 700 }}>{manifest.track.title}</div>
          <div style={{ fontSize: 18, color: palette.muted }}>{manifest.track.artist}</div>
        </div>
        <div style={{ color: palette.accent, fontSize: 18 }}>
          {Math.round(manifest.audio_analysis.bpm)} BPM
        </div>
      </div>

      <div style={{ display: "flex", flexWrap: "wrap", gap: "12px 18px", justifyContent: "center" }}>
        {(activeLine?.words || []).map((word, idx) => {
          const wordStartFrame = Math.round((word.start - clipStart) * fps);
          const pop = spring({
            frame: frame - wordStartFrame,
            fps,
            config: { damping: 14, stiffness: 180 },
          });
          const isCurrent = t >= word.start && t <= word.end;
          const isSpoken = t >= word.start;

          return (
            <span
              key={`${activeLine?.index}-${idx}`}
              style={{
                fontSize: 56,
                fontWeight: typography.weight,
                fontStyle: word.emphasis ? "italic" : "normal",
                color: isCurrent
                  ? word.emphasis
                    ? palette.secondary_accent || palette.accent
                    : palette.accent
                  : isSpoken
                  ? palette.text
                  : palette.muted,
                opacity: isSpoken ? 1 : 0.35,
                transform: `translateY(${(1 - pop) * 14}px) scale(${isCurrent ? 1.06 : 1})`,
              }}
            >
              {word.text}
            </span>
          );
        })}
      </div>

      <div style={{ height: 6, background: `${palette.muted}40`, borderRadius: 999 }}>
        <div
          style={{
            height: "100%",
            width: `${Math.min(100, (t / manifest.track.duration_sec) * 100)}%`,
            background: palette.accent,
            borderRadius: 999,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
