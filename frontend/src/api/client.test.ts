import { describe, expect, it, vi, beforeEach } from "vitest";

import { fetchHealth, predictMatch } from "./client";

describe("api client", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("fetches health", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({ status: "ok" }),
      } as Response),
    );

    await expect(fetchHealth()).resolves.toEqual({ status: "ok" });
  });

  it("posts prediction requests", async () => {
    const response = {
      home_win_prob: 0.5,
      draw_prob: 0.2,
      away_win_prob: 0.3,
      model_version: "20240616",
    };

    const fetchMock = vi
      .fn()
      .mockResolvedValue({ ok: true, json: async () => response } as Response);
    vi.stubGlobal("fetch", fetchMock);

    await expect(
      predictMatch({
        home_team: "A",
        away_team: "B",
        league: "WC",
        season: "2020",
        date: "2020-01-01",
      }),
    ).resolves.toEqual(response);

    expect(fetchMock).toHaveBeenCalledTimes(1);
  });
});
