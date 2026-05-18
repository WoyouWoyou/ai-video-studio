import {api} from './client';

export type ProviderStatus = {
  kind: string;
  name: string;
  available: boolean;
  requires_env: string[];
  themes?: string[];
  layouts?: string[];
  animations?: string[];
};

export async function getProviders() {
  return (await api.get<ProviderStatus[]>('/api/providers')).data;
}
