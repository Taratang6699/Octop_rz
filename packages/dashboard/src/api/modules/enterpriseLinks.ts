import { request } from "../request";

export interface EnterpriseLinks {
  knowledge_base_url: string;
  model_billing_url: string;
}

export const enterpriseLinksApi = {
  get: () => request<EnterpriseLinks>("/settings/enterprise-links"),

  save: (links: EnterpriseLinks) =>
    request<EnterpriseLinks>("/settings/enterprise-links", {
      method: "PUT",
      body: JSON.stringify(links),
    }),
};
