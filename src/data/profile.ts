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
    { name: 'a16z frontier research', url: 'https://a16zcrypto.com' },
    { name: 'Imperial College London', url: 'https://www.imperial.ac.uk' },
  ],
  location: 'London, UK',
  email: 'centelles.alberto@gmail.com',
  tagline:
    'Post-quantum cryptography, lattice-based proof systems, and succinct zero-knowledge arguments.',
  bio: [
    'I am a cryptography researcher at a16z frontier research and a PhD researcher at Imperial College London. My work focuses on post-quantum cryptographic primitives and proof systems designed for concrete efficiency.',
    'Recent work spans lattice-based polynomial commitments and statistical zero-knowledge compilers, post-quantum signature aggregation for Falcon and ML-DSA, compact lattice signatures from Module-LWE and Module-SIS, and hash-based RISC-V zkVMs over binary fields.',
  ],
  interests: [
    'Lattice-based cryptography',
    'Post-quantum signature aggregation',
    'Zero-knowledge proofs & zkVMs',
    'Sum-check & polynomial commitments',
  ],
  links: [
    {
      label: 'GitHub',
      href: 'https://github.com/Acentelles',
      handle: 'github.com/Acentelles',
      external: true,
    },
    {
      label: 'Email',
      href: 'mailto:centelles.alberto@gmail.com',
      handle: 'centelles.alberto@gmail.com',
      external: false,
    },
  ] as ProfileLink[],
  /** Name variants bolded automatically in author lists */
  authorHighlights: ['Alberto Centelles', 'Alberto Centelles Hidalgo'],
};
