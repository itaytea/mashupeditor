import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("./api.js", () => ({
  api: {
    config: vi.fn(),
    library: vi.fn(),
    playlist: vi.fn(),
    drafts: vi.fn(),
    jobs: vi.fn(),
    pairs: vi.fn(),
  },
  draftUrl: (id, file) => `/api/drafts/${id}/${file}`,
  youtubeUrl: () => "https://example.com",
}));

import { api } from "./api.js";
import App from "./App.jsx";

describe("App", () => {
  beforeEach(() => {
    // jsdom has no canvas; the spectrum analyser draws on one.
    vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue(
      new Proxy({}, { get: () => () => {}, set: () => true }),
    );
    api.config.mockResolvedValue({ music_dir: "/music", find_dir: "/dl", watch: false });
    api.library.mockResolvedValue([]);
    api.playlist.mockResolvedValue(null);
    api.drafts.mockResolvedValue([]);
    api.jobs.mockResolvedValue([]);
    api.pairs.mockResolvedValue({ pairs: [], tracks: {} });
  });

  afterEach(() => {
    cleanup();
    vi.restoreAllMocks();
  });

  it("renders the main window and loads initial data", async () => {
    const { container } = render(<App />);

    expect(container.querySelector(".desktop")).not.toBeNull();
    expect(container.querySelector(".wa-main")).not.toBeNull();
    expect(screen.getByText(/Only audio files you own are processed/)).toBeTruthy();

    await waitFor(() => expect(api.config).toHaveBeenCalled());
    await waitFor(() => expect(api.drafts).toHaveBeenCalled());
    expect(api.jobs).toHaveBeenCalled();
    expect(api.library).toHaveBeenCalled();
    expect(api.playlist).toHaveBeenCalled();
    expect(screen.queryByRole("alertdialog")).toBeNull();
  });
});
