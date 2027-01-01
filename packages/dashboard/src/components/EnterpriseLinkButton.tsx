import { useEffect, useState } from "react";
import { Button } from "@octop/ui";
import { useTranslation } from "react-i18next";
import {
  enterpriseLinksApi,
  type EnterpriseLinks,
} from "@/api/modules/enterpriseLinks";

interface EnterpriseLinkButtonProps {
  link: keyof EnterpriseLinks;
  label: string;
}

export default function EnterpriseLinkButton({
  link,
  label,
}: EnterpriseLinkButtonProps) {
  const { t } = useTranslation();
  const [url, setUrl] = useState("");

  useEffect(() => {
    let cancelled = false;
    void enterpriseLinksApi
      .get()
      .then((links) => {
        if (!cancelled) setUrl(links[link]);
      })
      .catch(() => {
        if (!cancelled) setUrl("");
      });
    return () => {
      cancelled = true;
    };
  }, [link]);

  return (
    <Button
      href={url || undefined}
      target={url ? "_blank" : undefined}
      rel={url ? "noopener noreferrer" : undefined}
      disabled={!url}
      title={url ? undefined : t("enterpriseLinks.notConfigured")}
    >
      {label}
    </Button>
  );
}
