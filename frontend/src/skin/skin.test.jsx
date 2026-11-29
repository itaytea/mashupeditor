import "@testing-library/jest-dom/vitest";
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import Window from "./Window.jsx";
import { ChromeButton, Pill, Progress, TrackList, formatTime } from "./controls.jsx";

afterEach(cleanup);

describe("Window", () => {
  it("renders the title and children", () => {
    render(<Window title="Playlist">content</Window>);
    expect(screen.getByRole("heading", { name: "Playlist" })).toBeInTheDocument();
    expect(screen.getByText("content")).toBeInTheDocument();
  });

  it("calls onClose when the close button is clicked", () => {
    const onClose = vi.fn();
    render(<Window title="Playlist" onClose={onClose} />);
    fireEvent.click(screen.getByRole("button", { name: "Close Playlist" }));
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("omits the close button without onClose", () => {
    render(<Window title="Playlist" />);
    expect(screen.queryByRole("button", { name: "Close Playlist" })).toBeNull();
  });

  it("renders the footer and hides body and footer when shaded", () => {
    render(<Window title="Playlist" footer={<span>foot</span>}>body</Window>);
    expect(screen.getByText("foot")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Shade Playlist" }));
    expect(screen.queryByText("foot")).toBeNull();
    expect(screen.queryByText("body")).toBeNull();
    expect(screen.getByRole("button", { name: "Expand Playlist" })).toHaveAttribute("aria-pressed", "true");
  });

  it("supports the tab variant", () => {
    render(<Window title="EQ" variant="tab">x</Window>);
    expect(screen.getByRole("heading", { name: "EQ" })).toHaveClass("wa-tab-label");
  });
});

describe("Pill", () => {
  it("reflects on state via aria-pressed and class", () => {
    render(<Pill on>EQ</Pill>);
    const pill = screen.getByRole("button", { name: "EQ" });
    expect(pill).toHaveAttribute("aria-pressed", "true");
    expect(pill).toHaveClass("is-on");
  });

  it("is not pressed when off and has no aria-pressed when on is undefined", () => {
    const { rerender } = render(<Pill on={false}>EQ</Pill>);
    expect(screen.getByRole("button")).toHaveAttribute("aria-pressed", "false");
    rerender(<Pill>EQ</Pill>);
    expect(screen.getByRole("button")).not.toHaveAttribute("aria-pressed");
  });

  it("fires onClick", () => {
    const onClick = vi.fn();
    render(<Pill onClick={onClick}>PL</Pill>);
    fireEvent.click(screen.getByRole("button", { name: "PL" }));
    expect(onClick).toHaveBeenCalledTimes(1);
  });
});

describe("ChromeButton", () => {
  it("uses label as accessible name and title, and handles clicks", () => {
    const onClick = vi.fn();
    render(<ChromeButton icon="play" label="Play" onClick={onClick} />);
    const btn = screen.getByRole("button", { name: "Play" });
    expect(btn).toHaveAttribute("title", "Play");
    fireEvent.click(btn);
    expect(onClick).toHaveBeenCalledTimes(1);
  });
});

describe("Progress", () => {
  it("shows the value as a percentage", () => {
    render(<Progress value={0.42} />);
    expect(screen.getByRole("progressbar")).toHaveAttribute("aria-valuenow", "42");
  });

  it("treats a missing value as 0", () => {
    render(<Progress />);
    expect(screen.getByRole("progressbar")).toHaveAttribute("aria-valuenow", "0");
  });
});

describe("TrackList", () => {
  it("renders the empty text when provided", () => {
    render(<TrackList label="Tracks" empty="No tracks" />);
    expect(screen.getByLabelText("Tracks")).toBeInTheDocument();
    expect(screen.getByText("No tracks")).toBeInTheDocument();
  });

  it("renders children without empty text", () => {
    render(<TrackList label="Tracks"><div>row</div></TrackList>);
    expect(screen.getByText("row")).toBeInTheDocument();
    expect(document.querySelector(".wa-list-empty")).toBeNull();
  });
});

describe("formatTime", () => {
  it("formats minutes and seconds", () => {
    expect(formatTime(0)).toBe("00:00");
    expect(formatTime(65)).toBe("01:05");
    expect(formatTime(599.9)).toBe("09:59");
  });

  it("formats hours", () => {
    expect(formatTime(3661)).toBe("1:01:01");
  });

  it("treats invalid or negative input as zero", () => {
    expect(formatTime(-5)).toBe("00:00");
    expect(formatTime(NaN)).toBe("00:00");
    expect(formatTime(Infinity)).toBe("00:00");
  });
});
