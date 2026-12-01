import { getCollection, type CollectionEntry } from 'astro:content';

export type Post = CollectionEntry<'blog'>;

export const CATEGORIES = [
  { name: 'Research and Publishing', slug: 'research-and-publishing', section: undefined, intro: 'Practical guides on research design, academic writing, peer review, referencing and ethical publishing.' },
  { name: 'Law and Constitutional Studies', slug: 'law-and-constitutional-studies', section: 'law-and-constitutional-studies', intro: 'Plain-language explainers on Indian law, the Constitution, courts and legal reform.' },
  { name: 'Health and Nursing Sciences', slug: 'health-and-nursing-sciences', section: 'health-and-nursing-sciences', intro: 'Explainers on public health, nursing practice, patient safety and health policy in India.' },
  { name: 'Hindi Language and Literature', slug: 'hindi-language-and-literature', section: 'hindi-language-and-literature', intro: 'Movements, writers and debates in Hindi language and literature, explained for students and researchers.' },
  { name: 'History, Heritage and Culture', slug: 'history-heritage-and-culture', section: 'history-heritage-and-culture', intro: 'Indian history, heritage and culture, and the sources and methods historians use.' },
  { name: 'Education and Pedagogy', slug: 'education-and-pedagogy', section: 'education-and-pedagogy', intro: 'NEP 2020, classroom practice, assessment and teacher education, explained.' },
  { name: 'Society, Economy and Public Policy', slug: 'society-economy-and-public-policy', section: 'society-economy-and-public-policy', intro: 'Governance, federalism, the economy and social policy in India, explained with evidence.' },
  { name: 'Science, Technology and Environment', slug: 'science-technology-and-environment', section: 'science-technology-and-environment', intro: 'Climate, environment, energy and technology explainers for researchers and readers.' },
] as const;

export const categorySlug = (name: string) => CATEGORIES.find((c) => c.name === name)?.slug ?? 'research-and-publishing';

export const postTime = (post: Post) => new Date(`${post.data.date} UTC`).getTime() || 0;

/** Posts that are not drafts and whose date has arrived. Future-dated posts go live on the first build after their date. */
export async function publishedPosts(): Promise<Post[]> {
  const now = Date.now();
  const posts = (await getCollection('blog'))
    .filter((p) => !p.data.draft && postTime(p) <= now)
    .sort((a, b) => postTime(b) - postTime(a) || a.data.title.localeCompare(b.data.title));
  // Posts sharing a date are interleaved by category, so every page of the blog mixes subjects.
  const out: Post[] = [];
  let i = 0;
  while (i < posts.length) {
    const t = postTime(posts[i]);
    const group = posts.filter((p) => postTime(p) === t);
    const queues = CATEGORIES.map((c) => group.filter((p) => p.data.category === c.name));
    while (queues.some((q) => q.length)) queues.forEach((q) => q.length && out.push(q.shift()!));
    i += group.length;
  }
  return out;
}

export const readingMinutes = (body = '') => Math.max(1, Math.round(body.split(/\s+/).filter(Boolean).length / 200));

export const isoDate = (date: string) => {
  const t = new Date(`${date} UTC`);
  return Number.isNaN(t.getTime()) ? undefined : t.toISOString().slice(0, 10);
};

export const PAGE_SIZE = 12;
