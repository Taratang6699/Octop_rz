import { useEffect, useState } from "react";
import { Button, Input, message } from "@octop/ui";
import { useTranslation } from "react-i18next";
import {
  enterpriseLinksApi,
  type EnterpriseLinks,
} from "@/api/modules/enterpriseLinks";

const EMPTY_LINKS: EnterpriseLinks = {
  knowledge_base_url: "",
  model_billing_url: "",
};

export default function EnterpriseLinksPanel() {
  const { t } = useTranslation();
  const [links, setLinks] = useState<EnterpriseLinks>(EMPTY_LINKS);
  const [savedLinks, setSavedLinks] = useState<EnterpriseLinks>(EMPTY_LINKS);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    let cancelled = false;
    void enterpriseLinksApi
      .get()
      .then((current) => {
        if (cancelled) return;
        setLinks(current);
        setSavedLinks(current);
      })
      .catch((error: unknown) => {
        if (!cancelled) {
          message.error(
            error instanceof Error
              ? error.message
              : t("enterpriseLinks.loadFailed"),
          );
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [t]);

  const update = (key: keyof EnterpriseLinks, value: string) => {
    setLinks((current) => ({ ...current, [key]: value }));
  };

  const save = async () => {
    setSaving(true);
    try {
      const updated = await enterpriseLinksApi.save({
        knowledge_base_url: links.knowledge_base_url.trim(),
        model_billing_url: links.model_billing_url.trim(),
      });
      setLinks(updated);
      setSavedLinks(updated);
      message.success(t("enterpriseLinks.saveSuccess"));
    } catch (error) {
      message.error(
        error instanceof Error ? error.message : t("common.saveFailed"),
      );
    } finally {
      setSaving(false);
    }
  };

  const dirty =
    links.knowledge_base_url !== savedLinks.knowledge_base_url ||
    links.model_billing_url !== savedLinks.model_billing_url;

  return (
    <section className="shrink-0 rounded-lg border border-border bg-card p-3">
      <div className="mb-2 flex items-center justify-between gap-3">
        <div>
          <h3 className="m-0 text-sm font-semibold">
            {t("enterpriseLinks.title")}
          </h3>
          <p className="m-0 mt-1 text-xs text-muted-foreground">
            {t("enterpriseLinks.description")}
          </p>
        </div>
        <Button
          type="primary"
          size="small"
          loading={saving}
          disabled={loading || !dirty}
          onClick={() => void save()}
        >
          {t("common.save")}
        </Button>
      </div>
      <div className="grid grid-cols-1 gap-2 md:grid-cols-2">
        <label className="flex min-w-0 flex-col gap-1 text-xs text-muted-foreground">
          {t("enterpriseLinks.knowledgeBase")}
          <Input
            value={links.knowledge_base_url}
            disabled={loading || saving}
            placeholder="https://rz-wk-test.hengjiuying.com/"
            onChange={(event) =>
              update("knowledge_base_url", event.target.value)
            }
          />
        </label>
        <label className="flex min-w-0 flex-col gap-1 text-xs text-muted-foreground">
          {t("enterpriseLinks.modelBilling")}
          <Input
            value={links.model_billing_url}
            disabled={loading || saving}
            placeholder="https://rz-ltlm-test.hengjiuying.com/"
            onChange={(event) =>
              update("model_billing_url", event.target.value)
            }
          />
        </label>
      </div>
    </section>
  );
}
