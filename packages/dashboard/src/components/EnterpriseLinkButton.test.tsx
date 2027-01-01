import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import EnterpriseLinkButton from "./EnterpriseLinkButton";

const mocks = vi.hoisted(() => ({
  get: vi.fn(),
}));

vi.mock("@/api/modules/enterpriseLinks", () => ({
  enterpriseLinksApi: { get: mocks.get },
}));

afterEach(() => {
  mocks.get.mockReset();
});

describe("EnterpriseLinkButton", () => {
  it("loads the configured URL and opens it in a new tab", async () => {
    mocks.get.mockResolvedValue({
      knowledge_base_url: "https://knowledge.example/",
      model_billing_url: "https://billing.example/",
    });

    render(
      <EnterpriseLinkButton
        link="knowledge_base_url"
        label="Open enterprise knowledge base"
      />,
    );

    const link = await screen.findByRole("link", {
      name: "Open enterprise knowledge base",
    });
    expect(link).toHaveAttribute("href", "https://knowledge.example/");
    expect(link).toHaveAttribute("target", "_blank");
    expect(link).toHaveAttribute("rel", "noopener noreferrer");
  });
});
