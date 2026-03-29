import { useTranslation } from "react-i18next";
import toast from "react-hot-toast";

import { Button } from "@/components/ui";

export function UiPlaygroundPage() {
  const { t } = useTranslation();

  return (
    <div className="p-6 space-y-4">
      <h1 className="text-2xl font-semibold">{t("ui.playground")}</h1>

      <div className="flex gap-3">
        <Button onClick={() => toast.success("Hello!")}>Toast</Button>
        <Button variant="outline">Outline</Button>
      </div>
    </div>
  );
}
