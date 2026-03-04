import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import requests
from PIL import Image, ImageTk, ImageDraw
from io import BytesIO
import webbrowser

TOKEN = "MTM5NjIxODc2NTU0ODcyMDE2OQ.GnVvFJ.CwjkrUB05if44RpgwPe7dH85ZJ5K1KuR-nYkao"

class DiscordProfileViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Discord Profile Viewer - Python Edition 2026")
        self.root.geometry("900x850")
        self.root.configure(bg="#0a0c12")
        self.root.resizable(True, True)

        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TLabel", background="#0a0c12", foreground="#e3e5e8", font=("Inter", 12))
        style.configure("Header.TLabel", font=("Inter", 24, "bold"), foreground="#ffffff")
        style.configure("Subtitle.TLabel", font=("Inter", 14), foreground="#a0a4aa")
        
        style.configure("TEntry", fieldbackground="#1e212a", foreground="#ffffff", font=("Roboto Mono", 12), insertcolor="#5865f2")
        style.map("TEntry", fieldbackground=[("focus", "#1e212a")], bordercolor=[("focus", "#5865f2")])
        
        style.configure("TButton", background="#5865f2", foreground="#ffffff", font=("Inter", 12, "bold"), borderwidth=0)
        style.map("TButton", background=[("active", "#4752c4")])
        
        style.configure("TFrame", background="#16181f")
        style.configure("Info.TLabel", background="#1e212a", foreground="#b9bbbe", font=("Roboto Mono", 11))

        header_frame = tk.Frame(root, bg="#0a0c12")
        header_frame.pack(pady=20, fill="x")
        
        ttk.Label(header_frame, text="Discord Profile Viewer", style="Header.TLabel").pack()
        ttk.Label(header_frame, text="Edition Python 2026 • Charge avatars, bannières & infos + Téléchargements", style="Subtitle.TLabel").pack()

        self.token = TOKEN
        if not self.token:
            self.token_frame = tk.Frame(root, bg="#0a0c12")
            self.token_frame.pack(pady=10, fill="x", padx=40)
            ttk.Label(self.token_frame, text="Bot Token Discord :").pack(side="left", padx=10)
            self.token_entry = ttk.Entry(self.token_frame, width=60, show="*", style="TEntry")
            self.token_entry.pack(side="left", fill="x", expand=True)
        else:
            self.token_entry = None  

        self.id_frame = tk.Frame(root, bg="#0a0c12")
        self.id_frame.pack(pady=10, fill="x", padx=40)
        ttk.Label(self.id_frame, text="ID Utilisateur Discord :").pack(side="left", padx=10)
        self.userid_entry = ttk.Entry(self.id_frame, width=60, style="TEntry")
        self.userid_entry.pack(side="left", fill="x", expand=True)
        self.userid_entry.bind("<Return>", lambda e: self.load_profile())

        load_btn = ttk.Button(root, text="Charger le Profil", command=self.load_profile, style="TButton")
        load_btn.pack(pady=20)

        self.profile_canvas = tk.Canvas(root, bg="#0a0c12", highlightthickness=0)
        self.profile_canvas.pack(pady=20, padx=40, fill="both", expand=True)

        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.profile_canvas.yview)
        scrollbar.pack(side="right", fill="y")

        self.profile_frame = ttk.Frame(self.profile_canvas, style="TFrame")
        self.profile_frame.bind("<Configure>", lambda e: self.profile_canvas.configure(scrollregion=self.profile_canvas.bbox("all")))

        self.profile_canvas.create_window((0, 0), window=self.profile_frame, anchor="nw")
        self.profile_canvas.configure(yscrollcommand=scrollbar.set)

        self.banner_label = tk.Label(self.profile_frame, bg="#2c2f33", height=200, width=800, relief="flat")
        self.banner_label.pack(fill="x", pady=10)

        avatar_frame = tk.Frame(self.profile_frame, bg="#16181f")
        avatar_frame.pack(pady=10)
        self.avatar_label = tk.Label(avatar_frame, bg="#16181f", relief="raised", borderwidth=4, bd=4)
        self.avatar_label.pack()

        self.name_label = ttk.Label(self.profile_frame, text="Nom : ...", font=("Inter", 18, "bold"), style="TLabel")
        self.name_label.pack(pady=10)

        self.info_text = tk.Text(
            self.profile_frame,
            height=12,
            width=80,
            wrap="word",
            bg="#1e212a",
            fg="#b9bbbe",
            font=("Roboto Mono", 11),
            insertbackground="#5865f2",
            selectbackground="#5865f2",
            selectforeground="white",
            relief="flat",
            borderwidth=2
        )
        self.info_text.pack(pady=10, padx=20, fill="x", expand=False)

        self.buttons_frame = tk.Frame(self.profile_frame, bg="#16181f")
        self.buttons_frame.pack(pady=20, fill="x")

        self.link_btn = ttk.Button(self.buttons_frame, text="Ouvrir sur Discord →", command=self.open_profile_link, style="TButton")
        self.link_btn.pack(side="left", padx=10)
        self.link_btn.pack_forget()

        self.download_avatar_btn = ttk.Button(self.buttons_frame, text="Télécharger Avatar (PP)", command=self.download_avatar, style="TButton")
        self.download_avatar_btn.pack(side="left", padx=10)
        self.download_avatar_btn.pack_forget()

        self.download_banner_btn = ttk.Button(self.buttons_frame, text="Télécharger Bannière", command=self.download_banner, style="TButton")
        self.download_banner_btn.pack(side="left", padx=10)
        self.download_banner_btn.pack_forget()

        self.user_id = None
        self.avatar_url = None
        self.banner_url = None

    def load_profile(self):
        if self.token_entry:
            token = self.token_entry.get().strip()
        else:
            token = self.token

        userid = self.userid_entry.get().strip()

        if not userid or not userid.isdigit() or len(userid) < 17:
            messagebox.showerror("Erreur", "ID invalide (17-19 chiffres)")
            return

        if not token:
            messagebox.showerror("Erreur", "Bot Token requis (hardcode-le dans le code ou entre-le)")
            return

        try:
            headers = {
                "Authorization": f"Bot {token}",
                "User-Agent": "ProfileViewer/1.0"
            }
            response = requests.get(f"https://discord.com/api/v10/users/{userid}", headers=headers)
            response.raise_for_status()
            user = response.json()

            self.avatar_url = "https://cdn.discordapp.com/embed/avatars/0.png"
            if user.get("avatar"):
                ext = "gif" if user["avatar"].startswith("a_") else "png"
                self.avatar_url = f"https://cdn.discordapp.com/avatars/{userid}/{user['avatar']}.{ext}?size=512"

            self.banner_url = "https://via.placeholder.com/900x240/2c2f33/5865f2?text=Pas+de+banni%C3%A8re"
            if user.get("banner"):
                ext = "gif" if user["banner"].startswith("a_") else "png"
                self.banner_url = f"https://cdn.discordapp.com/banners/{userid}/{user['banner']}.{ext}?size=1024"

            self.display_image(self.avatar_url, self.avatar_label, size=(140, 140), circle=True)
            self.display_image(self.banner_url, self.banner_label, size=(900, 240))

            display_name = user.get("global_name") or user.get("username") or "Inconnu"
            username = user.get("username") or "Inconnu"
            accent_color = f"#{user.get('accent_color', 0):06x}" if user.get("accent_color") else "Aucune (Défaut)"

            info = f"Nom d'affichage : {display_name}\n\n"
            info += f"Username : @{username}\n\n"
            info += f"ID complet : {userid}\n\n"
            info += f"Couleur d'accent : {accent_color}\n\n"
            info += f"Avatar animé : {'Oui (Nitro probable)' if user.get('avatar', '').startswith('a_') else 'Non'}\n\n"
            info += f"Bannière animée : {'Oui (Nitro probable)' if user.get('banner', '').startswith('a_') else 'Non'}\n\n"

            if user.get("discriminator") and user["discriminator"] != "0":
                info += f"Ancien Discriminateur : #{user['discriminator']}\n\n"

            self.name_label.config(text=display_name, foreground=accent_color if accent_color != "Aucune (Défaut)" else "#e3e5e8")
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(tk.END, info)

            self.user_id = userid
            self.link_btn.pack()
            self.download_avatar_btn.pack()
            self.download_banner_btn.pack()

        except requests.exceptions.HTTPError as e:
            status = e.response.status_code
            if status == 401:
                err = "Token invalide ou expiré – vérifie-le !"
            elif status == 404:
                err = "Utilisateur introuvable (ID erroné ?)"
            else:
                err = f"Erreur API Discord : {status} – {e.response.text}"
            messagebox.showerror("Erreur", err)
        except Exception as e:
            messagebox.showerror("Erreur", f"Problème inattendu : {str(e)}")

    def display_image(self, url, label, size, circle=False):
        try:
            response = requests.get(url)
            response.raise_for_status()
            img = Image.open(BytesIO(response.content))
            img = img.resize(size, Image.LANCZOS)
            
            if circle:
                mask = Image.new("L", size, 0)
                draw = ImageDraw.Draw(mask)
                draw.ellipse((0, 0) + size, fill=255)
                img.putalpha(mask)

            photo = ImageTk.PhotoImage(img)
            label.config(image=photo)
            label.image = photo
        except:
            label.config(text="Image indisponible", fg="#ed4245")

    def download_image(self, url, default_name):
        if not url or "placeholder" in url:
            messagebox.showwarning("Attention", "Aucune image disponible à télécharger")
            return

        ext = url.split('.')[-1].split('?')[0] 
        initialfile = f"{default_name}.{ext}"

        file_path = filedialog.asksaveasfilename(
            defaultextension=f".{ext}",
            filetypes=[(f"Image {ext.upper()}", f"*.{ext}"), ("Tous les fichiers", "*.*")],
            initialfile=initialfile
        )
        if not file_path:
            return

        try:
            response = requests.get(url)
            response.raise_for_status()
            with open(file_path, 'wb') as f:
                f.write(response.content)
            messagebox.showinfo("Succès", f"Téléchargé avec succès :\n{file_path}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Échec du téléchargement :\n{str(e)}")

    def download_avatar(self):
        self.download_image(self.avatar_url, f"avatar_{self.user_id or 'unknown'}")

    def download_banner(self):
        self.download_image(self.banner_url, f"banner_{self.user_id or 'unknown'}")

    def open_profile_link(self):
        if self.user_id:
            webbrowser.open(f"https://discord.com/users/{self.user_id}")

if __name__ == "__main__":
    root = tk.Tk()
    app = DiscordProfileViewer(root)
    root.mainloop()


#le token sert a rien il es relier a rien donc bon nique by skuiz.o