import Cookies from "js-cookie";
export async function apiLogout(url, access) {
    try {
        const res = await fetch(url, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${access}`,
                'Content-Type': 'application/json',
            },
            credentials: 'include',
        });

        let data;
        try {
            data = await res.clone().json();
        } catch {
            await res.text();
            Cookies.remove('accessToken');
            Cookies.remove('refreshToken');
            window.location.href = `/login?error=${encodeURIComponent("Eroare server.")}`; 
            return;    
        }

        Cookies.remove('accessToken');
        Cookies.remove('refreshToken');
        window.location.href = `/login?error=${encodeURIComponent(data.message || "Ai fost delogat.")}`;
        
    } catch (error) {
        Cookies.remove('accessToken');
        Cookies.remove('refreshToken');
        window.location.href = `/login?error=${encodeURIComponent("!-> " + error.message)}`;
    }
}
