import { describe, expect, it } from "vitest";
import { mount } from "@vue/test-utils";
import PrimeVue from "primevue/config";
import SearchBar from "../SearchBar.vue";

function mountBar() {
  return mount(SearchBar, { global: { plugins: [PrimeVue] } });
}

describe("SearchBar", () => {
  it("searches for what was typed, without the spaces around it", async () => {
    const bar = mountBar();

    await bar.find("input").setValue("  12 sample st ");
    await bar.find("form").trigger("submit");

    expect(bar.emitted("search")).toEqual([["12 sample st"]]);
  });

  it("searches for nothing while the box is empty", async () => {
    const bar = mountBar();

    await bar.find("input").setValue("   ");
    await bar.find("form").trigger("submit");

    expect(bar.emitted("search")).toBeUndefined();
  });

  it("starts with AI off, and the switch turns it on and off again", async () => {
    const bar = mountBar();
    const aiSwitch = bar.find("[role=switch]");
    expect(aiSwitch.text()).toBe("AI");
    expect(aiSwitch.attributes("aria-checked")).toBe("false");

    await aiSwitch.trigger("click");
    expect(aiSwitch.attributes("aria-checked")).toBe("true");

    await aiSwitch.trigger("click");
    expect(aiSwitch.attributes("aria-checked")).toBe("false");
  });

  it("takes the typed words as a question, not an address, while AI is on", async () => {
    const bar = mountBar();

    await bar.find("[role=switch]").trigger("click");
    await bar.find("input").setValue("which place is quiet in Glebe?");
    await bar.find("form").trigger("submit");

    expect(bar.emitted("ask")).toEqual([["which place is quiet in Glebe?"]]);
    expect(bar.emitted("search")).toBeUndefined();
  });

  it("invites a question in the box while AI is on", async () => {
    const bar = mountBar();
    expect(bar.find("input").attributes("placeholder")).toBe("Search an address or suburb");

    await bar.find("[role=switch]").trigger("click");

    expect(bar.find("input").attributes("placeholder")).toBe(
      "Which place is quiet in Newtown?",
    );
  });

  it("says so when the typed words are deleted", async () => {
    const bar = mountBar();

    await bar.find("input").setValue("fitzroy");
    await bar.find("input").setValue("");

    expect(bar.emitted("clear")).toHaveLength(1);
  });
});
