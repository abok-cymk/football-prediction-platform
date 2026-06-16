import { afterEach, describe, expect, it, vi } from "vitest";

import type { MatchPredictionResponse } from "../api/client";

describe("matches store", () => {
  afterEach(() => {
    vi.resetModules();
    vi.clearAllMocks();
  });

  it("emits prediction states after requestPrediction", async () => {
    const response: MatchPredictionResponse = {
      home_win_prob: 0.55,
      draw_prob: 0.25,
      away_win_prob: 0.2,
      model_version: "test-version",
    };

    vi.doMock("../api/client", () => ({
      predictMatch: vi.fn().mockResolvedValue(response),
    }));

    const module = await import("./matches.store");
    const states: unknown[] = [];
    const subscription = module.predictions$.subscribe((state) =>
      states.push(state),
    );

    await module.requestPrediction({
      home_team: "A",
      away_team: "B",
      league: "WC",
      season: "2020",
      date: "2020-01-01",
    });

    subscription.unsubscribe();

    expect(
      states.some(
        (state) => (state as { status: string }).status === "loading",
      ),
    ).toBe(true);
    expect(
      states.some(
        (state) => (state as { status: string }).status === "success",
      ),
    ).toBe(true);
  });
});
