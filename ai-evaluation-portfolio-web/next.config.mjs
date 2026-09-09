const onGitHubPages = process.env.GITHUB_ACTIONS === 'true';

export default {
  output: 'export',
  poweredByHeader: false,
  trailingSlash: true,
  ...(onGitHubPages ? { basePath: '/jkkj' } : {}),
};
