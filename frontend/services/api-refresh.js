export async function apiRefreshToken(url) {
  try {
    const res = await fetch(url, {
      method: 'POST',
      credentials: 'include',
    });

    if (!res.ok) {
      return { statusApiRefresh: res.status, messageApiRefresh: null, accessTokenApiRefresh: null, refreshTokenApiRefresh: null };
    }

    const data = await res.json();
    return {
      statusApiRefresh: res.status,
      messageApiRefresh: data?.message ?? null,
      accessTokenApiRefresh: data?.accessToken ?? null,
      refreshTokenApiRefresh: data?.refreshToken ?? null,
    };
  } catch {
    return { statusApiRefresh: 500, messageApiRefresh: null, accessTokenApiRefresh: null, refreshTokenApiRefresh: null };
  }
}
