import { AuthProvider } from "@/context/AuthContext";
import { GameProvider } from "@/context/GameContext";
import "./globals.css";

export default function RootLayout({ children }) {
  return (
    <html>
      <body>
        <AuthProvider>
          <GameProvider>
            {children}
          </GameProvider>
        </AuthProvider>
      </body>
    </html>
  );
}
