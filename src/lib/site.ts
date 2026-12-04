import settings from '../data/settings.json';

/** Fields the CMS removes from settings.json when they are saved empty. */
type OptionalSettings = {
  issnOnline?: string;
  phone?: string;
  web3formsKey?: string;
  googleFormUrl?: string;
  googleSiteVerification?: string;
  callForPapersDeadline?: string;
  bingSiteVerification?: string;
  whatsappNumber?: string;
  linkedinUrl?: string;
  facebookUrl?: string;
  xUrl?: string;
  instagramUrl?: string;
  youtubeUrl?: string;
};

export const site: typeof settings & OptionalSettings = settings;

type MailKey = keyof typeof settings.emailLocalParts;

/** Builds an address from the single domain field in settings.json. */
export function mail(key: MailKey): string {
  return `${settings.emailLocalParts[key]}@${settings.domain}`;
}

export const fullJournalName = site.journalTitle.trim();

/** Where "Submit" buttons go: the online submission form when set, otherwise the guidelines page. */
export const submitUrl = site.googleFormUrl || '/submission-guidelines';
export const submitIsExternal = submitUrl.startsWith('http');

export function issnLine(): string {
  return site.issnOnline ? `ISSN (Online): ${site.issnOnline}` : 'ISSN (Online): Applied for';
}

/** The bibliographic line every issue and article carries: volume, issue, month and year. */
export function issueLabel(issue: { volume: number; number: number; month?: string; period: string; year: number }): string {
  return `Vol. ${issue.volume}, Issue ${issue.number}, ${issue.month ?? issue.period} ${issue.year}`;
}

/** Sorts by an "order" field first, then alphabetically by a given key. */
export function byOrder<T extends { data: { order?: number } }>(a: T, b: T): number {
  return (a.data.order ?? 50) - (b.data.order ?? 50);
}

/** Shortens text to a search-snippet length at a word boundary. */
export function snippet(text: string, max = 158): string {
  const clean = text.replace(/\s+/g, ' ').trim();
  if (clean.length <= max) return clean;
  return clean.slice(0, clean.lastIndexOf(' ', max - 1)).replace(/[,;:.]$/, '') + '…';
}

/** WhatsApp click-to-chat link, or '' when no number is set in settings. */
export function whatsappLink(text = 'Hello, I would like to submit a research paper to International Research Insights.'): string {
  const digits = (site.whatsappNumber ?? '').replace(/\D/g, '');
  return digits.length >= 10 ? `https://wa.me/${digits}?text=${encodeURIComponent(text)}` : '';
}

/** Official social profiles set in settings, for footer links and structured data. */
export const socialLinks = (
  [
    ['LinkedIn', site.linkedinUrl],
    ['Facebook', site.facebookUrl],
    ['X', site.xUrl],
    ['Instagram', site.instagramUrl],
    ['YouTube', site.youtubeUrl],
  ] as const
)
  .filter(([, url]) => typeof url === 'string' && /^https:\/\//.test(url))
  .map(([label, url]) => ({ label, url: url as string }));
