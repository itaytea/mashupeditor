import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api, draftUrl, youtubeUrl } from "./api.js";

function ok(data) {
  return { ok: true, json: () => Promise.resolve(data) };
}

function fail(body, statusText = "Bad Request") {
  return {
    ok: false,
    statusText,
    json: () => (body === undefined ? Promise.reject(new SyntaxError("no json")) : Promise.resolve(body)),
  };
}

describe("api request wrapper", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
  });
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("sends GET without a body or Content-Type", async () => {
    fetch.mockResolvedValue(ok({ a: 1 }));
    await expect(api.config()).resolves.toEqual({ a: 1 });
    expect(fetch).toHaveBeenCalledWith("/api/config", {
      method: "GET",
      headers: undefined,
      body: undefined,
    });
  });

  it("sends a JSON body with Content-Type for POST", async () => {
    fetch.mockResolvedValue(ok({}));
    await api.scan("/music");
    expect(fetch).toHaveBeenCalledWith("/api/library/scan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ folder: "/music" }),
    });
  });

  it("omits Content-Type for a POST without a body", async () => {
    fetch.mockResolvedValue(ok({}));
    await api.lookup();
    const init = fetch.mock.calls[0][1];
    expect(fetch.mock.calls[0][0]).toBe("/api/lookup");
    expect(init.method).toBe("POST");
    expect(init.headers).toBeUndefined();
    expect(init.body).toBeUndefined();
  });

  it("uses a string detail as the error message", async () => {
    fetch.mockResolvedValue(fail({ detail: "nope" }));
    await expect(api.library()).rejects.toThrow("nope");
  });

  it("stringifies a non-string detail", async () => {
    const detail = [{ loc: ["body", "url"], msg: "field required" }];
    fetch.mockResolvedValue(fail({ detail }));
    await expect(api.loadPlaylist("x")).rejects.toThrow(JSON.stringify(detail));
  });

  it("falls back to statusText when the body is not JSON", async () => {
    fetch.mockResolvedValue(fail(undefined, "Bad Gateway"));
    await expect(api.jobs()).rejects.toThrow("Bad Gateway");
  });
});

describe("api.pairs", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(ok([])));
  });
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("builds the query string with defaults and no focus", async () => {
    await api.pairs("library");
    expect(fetch.mock.calls[0][0]).toBe("/api/pairs?scope=library&limit=100&owned=false");
  });

  it("URL-encodes focus", async () => {
    await api.pairs("playlist", 5, "a b&c/d", true);
    expect(fetch.mock.calls[0][0]).toBe(
      `/api/pairs?scope=playlist&limit=5&owned=true&focus=${encodeURIComponent("a b&c/d")}`,
    );
    expect(fetch.mock.calls[0][0]).toContain("focus=a%20b%26c%2Fd");
  });
});

describe("url helpers", () => {
  it("youtubeUrl encodes artist and title", () => {
    expect(youtubeUrl("AC/DC", "Back In Black")).toBe(
      "https://www.youtube.com/results?search_query=AC%2FDC%20Back%20In%20Black",
    );
  });

  it("youtubeUrl trims when the artist is empty", () => {
    expect(youtubeUrl("", "Song")).toBe("https://www.youtube.com/results?search_query=Song");
  });

  it("draftUrl points at the draft file", () => {
    expect(draftUrl("abc", "mix.mp3")).toBe("/api/drafts/abc/mix.mp3");
  });
});
