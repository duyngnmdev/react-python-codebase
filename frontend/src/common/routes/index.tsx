import type { ReactNode } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";

import { ROUTES } from "@/constants";
import { UiPlaygroundPage } from "@/pages/UiPlaygroundPage";

export function AppRoutes({ homeElement }: { homeElement: ReactNode }) {
  return (
    <BrowserRouter>
      <Routes>
        <Route path={ROUTES.HOME} element={homeElement} />
        <Route path={ROUTES.UI_PLAYGROUND} element={<UiPlaygroundPage />} />
      </Routes>
    </BrowserRouter>
  );
}

