import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";

import Home from "../app/page";

afterEach(cleanup);

test("renders the empty rules assistant", () => {
  render(<Home />);

  expect(screen.getByRole("heading", { name: "Rules Assistant", level: 1 })).toBeDefined();
  expect(screen.getByRole("region", { name: "Conversation" })).toBeDefined();
  expect(screen.getByText("No questions yet")).toBeDefined();
});

test("keeps the unfinished chat unavailable", () => {
  render(<Home />);

  expect(screen.getByRole("textbox", { name: "Your question" })).toHaveProperty("disabled", true);
  expect(screen.getByRole("button", { name: "Send question" })).toHaveProperty("disabled", true);
  expect(screen.getByText("Chat functionality is coming soon.")).toBeDefined();
});
