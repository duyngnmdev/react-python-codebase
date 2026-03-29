import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";

import { ROUTES } from "@/constants";
import { AppRoutes } from "@/common/routes";
import { MainLayout } from "@/components/layout/MainLayout";

function HomePage() {
  const { t } = useTranslation();
  return (
    <div className="p-6 space-y-3">
      <h1 className="text-2xl font-semibold">{t("app.title")}</h1>
      <Link className="text-slate-900 underline" to={ROUTES.UI_PLAYGROUND}>
        Go to UI Playground
      </Link>
    </div>
  );
}

export function App() {
  return (
    <MainLayout>
      <AppRoutes homeElement={<HomePage />} />
    </MainLayout>
  );
}

