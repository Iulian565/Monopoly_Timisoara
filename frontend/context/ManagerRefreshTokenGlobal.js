import Cookies from "js-cookie";
import { apiRefreshToken } from "@/services/api-refresh";
import {apiLogout} from "@/services/api-logout";
let refreshPromise = null;
let logoutTriggered = false;

export async function ManagerRefreshTokenGlobal() {
    if (!refreshPromise) {
        refreshPromise = (async () => {
            try {
                const { statusApiRefresh, accessTokenApiRefresh, refreshTokenApiRefresh } = await apiRefreshToken(
                    `${process.env.NEXT_PUBLIC_API_BASE_URL}/auth/refresh-token`,
                );

                if (statusApiRefresh === 200 && accessTokenApiRefresh) {
                    Cookies.set('accessToken', accessTokenApiRefresh);
                    if (refreshTokenApiRefresh) {
                        Cookies.set('refreshToken', refreshTokenApiRefresh);
                    }
                    return accessTokenApiRefresh;
                }
                
                if (!logoutTriggered) {
                    logoutTriggered = true;
                    const access = Cookies.get("accessToken");
                    await apiLogout(`${process.env.NEXT_PUBLIC_API_BASE_URL}/auth/logout`, access);
                }
                return null;
            } catch (e) {
                console.error("Eroare critică la refresh token:", e);
                return null;
            }
        })();

        refreshPromise.finally(() => {
            setTimeout(() => { refreshPromise = null; logoutTriggered = false; }, 500);
        });
    }
    return refreshPromise;
}
