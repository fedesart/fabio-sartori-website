import argparse
import instaloader
import time
import random
from datetime import datetime

def parse_date(date_str):
    """Converte una stringa DDMMYYYY in un oggetto datetime."""
    try:
        return datetime.strptime(date_str, "%d%m%Y")
    except ValueError:
        raise argparse.ArgumentTypeError(f"Formato data non valido: '{date_str}'. Usa DDMMYYYY (es. 25122025).")

def scarica_foto_profilo(username, start_date=None, end_date=None):
    L = instaloader.Instaloader(
        download_pictures=True,
        download_videos=False,
        download_video_thumbnails=False,
        download_geotags=False,
        download_comments=False,
        save_metadata=False,
        compress_json=False
    )

    try:
        print(f"Recupero informazioni per il profilo: {username}...")
        profile = instaloader.Profile.from_username(L.context, username)

        if profile.is_private:
            print("Errore: Il profilo è privato. Questo script funziona solo su profili pubblici.")
            return

        print(f"Post totali sul profilo: {profile.mediacount}")
        if start_date or end_date:
            dal = start_date.strftime("%d/%m/%Y") if start_date else "Inizio"
            al = end_date.strftime("%d/%m/%Y") if end_date else "Oggi"
            print(f"Filtro attivo -> Dal: {dal} | Al: {al}")

        scaricati = 0
        for post in profile.get_posts():
            # post.date_utc è un oggetto datetime naive (senza timezone) in UTC
            post_date = post.date_utc

            # Se il post è più recente della data di fine, lo saltiamo e continuiamo
            if end_date and post_date > end_date:
                continue

            # Poiché Instagram restituisce i post dal più recente al più vecchio,
            # se superiamo la data di inizio possiamo interrompere subito il ciclo!
            if start_date and post_date < start_date:
                print("Raggiunto il limite temporale inferiore. Interruzione ricerca.")
                break

            L.download_post(post, target=profile.username)
            scaricati += 1
            time.sleep(random.uniform(2, 5))

        print(f"Operazione completata! Scaricati {scaricati} post.")

    except instaloader.exceptions.ProfileNotExistsException:
        print(f"Errore: Il profilo '{username}' non esiste.")
    except instaloader.exceptions.ConnectionException as e:
        print(f"Errore di connessione o limite richieste superato: {e}")
    except Exception as e:
        print(f"Si è verificato un errore imprevisto: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scarica foto da un profilo Instagram pubblico.")
    parser.add_argument("username", help="Username del profilo Instagram (senza @)")
    parser.add_argument("--dal", type=parse_date, default=None, help="Data di inizio in formato DDMMYYYY (es. 01012024)")
    parser.add_argument("--al", type=parse_date, default=None, help="Data di fine in formato DDMMYYYY (es. 31122024)")

    args = parser.parse_args()

    # Imposta l'orario di fine giornata (23:59:59) per includere i post della data --al
    end_dt = args.al.replace(hour=23, minute=59, second=59) if args.al else None

    if args.dal and end_dt and args.dal > end_dt:
        print("Errore: La data '--dal' non può essere successiva alla data '--al'.")
    else:
        scarica_foto_profilo(args.username, start_date=args.dal, end_date=end_dt)
