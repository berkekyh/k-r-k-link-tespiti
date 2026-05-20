import socket, ssl, re, json
import tkinter as tk
from tkinter import messagebox, scrolledtext

renk = {"bg":"#2f3437", "panel":"#1f2326", "text":"#e8e6df", "entry":"#e8e6df", "yesil":"#7a8f7a", "kirmizi":"#8f6f6f"}
font = ("Segoe UI", 10, "bold")

def parca(url):
    url = url.strip()
    if not url.startswith("http"):
        url = "https://" + url
    protokol = "https" if url.startswith("https://") else "http"
    url = url.replace("https://", "").replace("http://", "")
    bol = url.split("/", 1)
    return protokol, bol[0], "/" + bol[1] if len(bol) > 1 else "/"

def baglan(url):
    protokol, domain, yol = parca(url)
    s = socket.socket()
    s.settimeout(5)
    if protokol == "https":
        s = ssl.create_default_context().wrap_socket(s, server_hostname=domain)
    s.connect((domain, 443 if protokol == "https" else 80))
    s.send(f"GET {yol} HTTP/1.1\r\nHost: {domain}\r\nConnection: close\r\n\r\n".encode())
    veri = b""
    while True:
        gelen = s.recv(4096)
        if not gelen:
            break
        veri += gelen
    s.close()
    return veri.decode(errors="ignore")

def kod(cevap):
    ara = re.search(r"HTTP/\d\.\d (\d+)", cevap.split("\r\n")[0])
    return int(ara.group(1)) if ara else 0

def linkler(html):
    bulunan = re.findall(r'href=["\'](.*?)["\']', html)
    return [x for x in bulunan if x.startswith("http")]

def yaz(metin):
    sonuc.insert(tk.END, metin)
    sonuc.see(tk.END)
    pencere.update()

def temizle():
    giris.delete(0, tk.END)
    sonuc.delete("1.0", tk.END)
    tekrar.pack_forget()
    kapat.pack_forget()

def tara():
    site = giris.get().strip()
    if site == "":
        messagebox.showwarning("Uyarı", "Lütfen site adresi girin.")
        return

    temizle()
    giris.insert(0, site)
    yaz("Tarama başlatıldı...\n\n")
    kirik, saglam = [], 0

    try:
        liste = linkler(baglan(site))
        yaz(f"Bulunan link sayısı: {len(liste)}\n\n")

        for link in liste:
            try:
                durum = kod(baglan(link))
                yaz(f"{link} -> {durum}\n")
                if durum == 404:
                    kirik.append({"link": link, "durum": durum})
                else:
                    saglam += 1
            except:
                yaz(f"{link} -> Bağlantı hatası\n")

        with open("kirik_linkler.json", "w", encoding="utf-8") as dosya:
            json.dump(kirik, dosya, ensure_ascii=False, indent=4)

        with open("rapor.txt", "w", encoding="utf-8") as rapor:
            rapor.write("KIRIK LINK RAPORU\n\n")
            rapor.write(f"Taranan site: {site}\n")
            rapor.write(f"Bulunan link sayısı: {len(liste)}\n")
            rapor.write(f"Kırık link sayısı: {len(kirik)}\n")
            rapor.write(f"Sağlam link sayısı: {saglam}\n\n")
            rapor.write("Kırık Linkler:\n")
            for item in kirik:
                rapor.write(item["link"] + " -> 404\n")

        yaz(f"\nTarama tamamlandı.\nKırık link: {len(kirik)}\nSağlam link: {saglam}\n")
        yaz("Sonuçlar kirik_linkler.json ve rapor.txt dosyalarına kaydedildi.\n")
        tekrar.pack(side="left", padx=10)
        kapat.pack(side="left", padx=10)

    except:
        messagebox.showerror("Hata", "Siteye bağlanılamadı. Adresi kontrol et.")

pencere = tk.Tk()
pencere.title("Kırık Link Tespit Aracı")
pencere.geometry("720x520")
pencere.configure(bg=renk["bg"])

tk.Label(pencere, text="Kırık Link Tespit Aracı", font=("Segoe UI", 15, "bold"), bg=renk["bg"], fg="white").pack(pady=15)
tk.Label(pencere, text="Site adresi:", font=font, bg=renk["bg"], fg="#d6d6d6").pack()

giris = tk.Entry(pencere, width=58, font=font, bg=renk["entry"], fg="#222", relief="flat")
giris.pack(pady=8, ipady=6)

tk.Button(pencere, text="Kırık Linkleri Taramaya Başla", command=tara, font=font, bg=renk["yesil"], fg="white", relief="flat", padx=15, pady=8).pack(pady=8)

sonuc = scrolledtext.ScrolledText(pencere, width=82, height=18, font=("Consolas", 9), bg=renk["panel"], fg=renk["text"], relief="flat")
sonuc.pack(pady=12)

alan = tk.Frame(pencere, bg=renk["bg"])
alan.pack()

tekrar = tk.Button(alan, text="Başka Site Tara", command=temizle, font=font, bg=renk["yesil"], fg="white", relief="flat", padx=20, pady=7)
kapat = tk.Button(alan, text="Kapat", command=pencere.destroy, font=font, bg=renk["kirmizi"], fg="white", relief="flat", padx=30, pady=7)

pencere.mainloop()