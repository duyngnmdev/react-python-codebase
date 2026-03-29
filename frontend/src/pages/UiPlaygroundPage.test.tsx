import { render } from "@testing-library/react";
import { screen } from "@testing-library/dom";

import { UiPlaygroundPage } from "@/pages/UiPlaygroundPage";

test("renders playground", () => {
  render(<UiPlaygroundPage />);
  expect(screen.getByText(/UI Playground/i)).toBeInTheDocument();
});
