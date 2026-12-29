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
    'I am a cryptography researcher and PhD candidate at Imperial College London. My work focuses on post-quantum signatures, lattice-based proof systems, and verifiable computation.',
    'Recent work spans lattice-based polynomial commitments and statistical zero-knowledge compilers, post-quantum signature aggregation for Falcon and ML-DSA, compact lattice signatures from Module-LWE and Module-SIS, and hash-based RISC-V zkVMs over binary fields.',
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
