export interface ProfileLink {
  label: string;
  href: string;
  handle: string;
  external?: boolean;
}

export const profile = {
  name: 'Alberto Centelles',
  fullName: 'Alberto Centelles Hidalgo',
  role: 'Cryptography Researcher',
  affiliations: [
    { name: 'Imperial College London', url: 'https://www.imperial.ac.uk' },
  ],
  previousOrganizations: [] as string[],
  location: 'London, UK',
  email: 'zk_albi@proton.me',
  tagline:
    'Post-quantum cryptography, lattice-based proof systems, and succinct zero-knowledge arguments.',
  bio: [
    'I am a cryptography researcher and PhD candidate at Imperial College London. My work focuses on lattice-based cryptography, from new algebraic primitives to fast post-quantum zero-knowledge proof systems, with applications including blockchains.',
    'Recent projects include compact lattice signature schemes, efficient post-quantum signature aggregation (Falcon and ML-DSA), lattice commitments from quaternion commutators, and lattice- and hash-based zkVMs.',
  ],
  interests: [
    'Lattice-based cryptography',
    'Post-quantum signatures',
    'Zero-knowledge proofs & zkVMs',
  ],
  links: [
    {
      label: 'GitHub',
      href: 'https://github.com/Acentelles',
      handle: 'github.com/Acentelles',
      external: true,
    },
    {
      label: 'X / Twitter',
      href: 'https://x.com/zk_albi',
      handle: '@zk_albi',
      external: true,
    },
    {
      label: 'Email',
      href: 'mailto:zk_albi@proton.me',
      handle: 'zk_albi@proton.me',
      external: false,
    },
  ] as ProfileLink[],
  /** Name variants bolded automatically in author lists */
  authorHighlights: ['Alberto Centelles', 'Alberto Centelles Hidalgo'],
};
