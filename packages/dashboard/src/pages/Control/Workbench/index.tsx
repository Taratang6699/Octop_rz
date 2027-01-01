import { useCallback, useMemo } from "react";
import { useTranslation } from "react-i18next";
import { Globe } from "lucide-react";
import PageShell from "@/layouts/PageShell";
import { usePathTabs } from "@/hooks/usePathTabs";
import { useCurrentUser } from "@/hooks/useCurrentUser";
import { userCan } from "@/utils/permissions";
import RemoteBrowserPage from "../RemoteBrowser";

export type WorkbenchTab = "browser";

const WORKBENCH_TABS = ["browser"] as const satisfies readonly WorkbenchTab[];

const TAB_ICONS = {
  browser: Globe,
} as const;

interface WorkbenchPageProps {
  /** True when the workbench keep-alive surface is currently shown. */
  isVisible?: boolean;
}

export default function WorkbenchPage({
  isVisible = true,
}: WorkbenchPageProps) {
  const { t } = useTranslation();
  const user = useCurrentUser();
  const isAllowed = useCallback(
    (tab: WorkbenchTab) => userCan(user, tab),
    [user],
  );
  const defaultTab: WorkbenchTab =
    WORKBENCH_TABS.find((tab) => userCan(user, tab)) ?? "browser";

  const { activeTab, handleTabChange, isMounted } = usePathTabs({
    basePath: "/workbench",
    tabs: WORKBENCH_TABS,
    storageKey: "octop:workbench:tab",
    defaultTab,
    isAllowed,
  });

  const pathTabs = useMemo(
    () => ({
      value: activeTab,
      onChange: handleTabChange,
      options: WORKBENCH_TABS.filter((value) => isAllowed(value)).map(
        (value) => {
          const Icon = TAB_ICONS[value];
          return {
            value,
            label: t(`workbench.tabs.${value}`),
            icon: <Icon size={14} strokeWidth={1.75} />,
          };
        },
      ),
    }),
    [activeTab, handleTabChange, isAllowed, t],
  );

  const browserVisible = isVisible && activeTab === "browser";
  const pageTitle = `${t("workbench.title")} / ${t(`workbench.tabs.${activeTab}`)}`;

  return (
    <PageShell
      title={pageTitle}
      subtitle={t("workbench.description")}
      fill
      pathTabs={pathTabs}
    >
      <div className="relative flex min-h-0 flex-1 flex-col overflow-hidden">
        {isMounted("browser") && (
          <div
            className="flex min-h-0 flex-1 flex-col overflow-hidden"
            style={{ display: activeTab === "browser" ? "flex" : "none" }}
            aria-hidden={activeTab !== "browser"}
          >
            <RemoteBrowserPage embedded isVisible={browserVisible} />
          </div>
        )}
      </div>
    </PageShell>
  );
}
