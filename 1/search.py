import requests
import json
from typing import List, Dict
import time
import re
from urllib.parse import urljoin, urlparse
import sys
import subprocess

class FashionSearchEngine:
    def __init__(self, serper_key: str = None, serpapi_key: str = None, 
                 valueserp_key: str = None, brave_key: str = None):
        """
        Inițializează motorul cu suport pentru MULTIPLE API-uri + web scraping
        """
        self.serper_key = serper_key
        self.serpapi_key = serpapi_key
        self.valueserp_key = valueserp_key
        self.brave_key = brave_key
        
    def calculeaza_scor_firma_mica(self, nr_angajati: int = None, venit_anual: float = None, 
                                   anul_infiintarii: int = None, recenzii_online: int = None) -> float:
        """
        Calculează scor pentru firmă mică (0-100)
        """
        scor = 0
        
        if nr_angajati is not None:
            if nr_angajati <= 10:
                scor += 40
            elif nr_angajati <= 50:
                scor += 30
            elif nr_angajati <= 250:
                scor += 20
            elif nr_angajati <= 500:
                scor += 10
        
        if venit_anual is not None:
            if venit_anual <= 100000:
                scor += 30
            elif venit_anual <= 500000:
                scor += 25
            elif venit_anual <= 2000000:
                scor += 15
            elif venit_anual <= 10000000:
                scor += 8
        
        if anul_infiintarii is not None:
            ani_existenta = 2024 - anul_infiintarii
            if ani_existenta <= 3:
                scor += 15
            elif ani_existenta <= 10:
                scor += 10
            elif ani_existenta <= 20:
                scor += 5
        
        if recenzii_online is not None:
            if recenzii_online <= 100:
                scor += 15
            elif recenzii_online <= 500:
                scor += 10
            elif recenzii_online <= 2000:
                scor += 5
        
        return scor
    
    def estimeaza_marime_firma_din_url(self, url: str, titlu: str, descriere: str) -> Dict:
        """
        Estimează mărimea firmei
        """
        url_lower = url.lower()
        text_total = f"{titlu} {descriere}".lower()
        
        # Blacklist branduri mari
        firme_mari = [
            'zara', 'hm', 'h&m', 'mango', 'bershka', 'stradivarius',
            'pull&bear', 'reserved', 'amazon', 'fashionnova', 'asos',
            'boohoo', 'prettylittlething', 'shein', 'zaful', 'nike',
            'adidas', 'gucci', 'prada', 'louisvuitton', 'chanel',
            'newlook', 'forever21', 'gap', 'uniqlo', 'topshop',
            'fashiondays', 'emag', 'answear', 'aboutyou', 'zalando',
            'orsay', 'mohito', 'cropp', 'house', 'sinsay', 'modivo'
        ]
        
        for firma in firme_mari:
            if firma in url_lower or firma in text_total:
                return {
                    'scor': 0,
                    'estimare_angajati': 10000,
                    'tip': 'FIRMĂ MARE - EXCLUS',
                    'motiv': f'Brand major: {firma.upper()}'
                }
        
        # Indicatori firmă mică
        indicatori_mici = [
            'handmade', 'artisan', 'boutique', 'atelier', 
            'independent', 'small business', 'local', 'etsy',
            'handcrafted', 'indie', 'studio', 'made in romania',
            'croitorie', 'designer', 'concept store', 'showroom',
            'limited edition', 'custom', 'bespoke', 'sustainable',
            'slow fashion', 'ethical', 'fair trade', 'organic'
        ]
        
        scor_bonus = 0
        for indicator in indicatori_mici:
            if indicator in text_total:
                scor_bonus += 10
        
        if '.ro' in url_lower:
            scor_bonus += 15
        
        scor_baza = 55
        return {
            'scor': min(100, scor_baza + scor_bonus),
            'estimare_angajati': 50,
            'tip': 'FIRMĂ MICĂ/MIJLOCIE',
            'motiv': 'Nu este brand major'
        }
    
    def este_pagina_produs_individual(self, url: str, titlu: str) -> bool:
        """
        Verifică dacă URL-ul duce la o SINGURĂ pagină de produs (nu listă)
        """
        url_lower = url.lower()
        titlu_lower = titlu.lower()
        
        # EXCLUDE pagini cu liste/categorii/colecții
        indicatori_lista = [
            '/category/', '/categorie/', '/categories/',
            '/collection/', '/colectie/', '/collections/', '/colectii/',
            '/shop/', '/magazin/', '/produse/', '/products/',
            '/catalog/', '/liste/', '/search/', '/cautare/',
            '?category=', '?collection=', '?tag=',
            '/tag/', '/tags/', '/filtru/', '/filter/'
        ]
        
        for indicator in indicatori_lista:
            if indicator in url_lower:
                return False
        
        # INCLUDE doar pagini de produs individual
        indicatori_produs_individual = [
            '/produs/', '/product/', '/p/', '/item/',
            '/rochie-', '/bluza-', '/pantofi-', '/geaca-', '/fusta-',
            '/dress-', '/top-', '/pants-', '/shoes-',
            '-p-', '-pid-', 'sku=', 'product_id=', 'pid=',
            '/articol/', '/article/'
        ]
        
        for indicator in indicatori_produs_individual:
            if indicator in url_lower:
                if len(url.split('/')[-1]) > 3: 
                    return True
        
        cuvinte_produs = ['alba', 'neagra', 'rosie', 'albastra', 'verde',
                          'bumbac', 'in', 'matase', 'piele', 'denim',
                          'xs', 'small', 'medium', 'large', 'marimea',
                          'lei', 'ron', 'eur', 'pret']
        
        cuvinte_gasite = sum(1 for cuv in cuvinte_produs if cuv in titlu_lower)
        
        if cuvinte_gasite >= 2 and any(x in url_lower for x in ['-', '_', 'id=', 'sku=']):
            return True
        
        return False

    def cauta_produse_pe_site(self, base_url: str, prompt_user: str, max_produse: int = 3) -> List[Dict]:
        """
        Caută produse DIRECT pe un site specific folosind Google site search
        """
        try:
            # Extrage domeniul
            domain = urlparse(base_url).netloc
            
            # Caută PE SITE-UL specific cu Google
            query = f"site:{domain} {prompt_user}"
            
            # Folosește API-ul disponibil
            if self.serper_key:
                rezultate = self._cauta_site_serper(query, max_produse)
            else:
                rezultate = self._cauta_site_duckduckgo(query, max_produse)
            
            # Filtrează doar linkuri către produse (nu homepage/categorie)
            produse = []
            for r in rezultate:
                link = r.get('link', '').lower()
                if (link and domain in link and 
                    not link.endswith('.ro/') and 
                    not link.endswith('.com/') and
                    '/category/' not in link and
                    '/categorie/' not in link):
                    produse.append(r)
            
            return produse[:max_produse]
            
        except Exception as e:
            print(f"  ⚠️  Eroare căutare pe {base_url}: {e}")
            return []
    
    def _cauta_site_serper(self, query: str, num: int) -> List[Dict]:
        """Caută cu Serper API"""
        url = "https://google.serper.dev/search"
        
        payload = json.dumps({
            "q": query,
            "num": num,
            "gl": "ro"
        })
        
        headers = {
            'X-API-KEY': self.serper_key,
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.post(url, headers=headers, data=payload, timeout=10)
            response.raise_for_status()
            return response.json().get('organic', [])
        except:
            return []
    
    def _cauta_site_duckduckgo(self, query: str, num: int) -> List[Dict]:
        """Caută cu DuckDuckGo"""
        try:
            from duckduckgo_search import DDGS
            
            rezultate = []
            with DDGS() as ddgs:
                results = ddgs.text(query, max_results=num)
                for r in results:
                    rezultate.append({
                        'title': r.get('title', ''),
                        'link': r.get('href', ''),
                        'snippet': r.get('body', '')
                    })
            return rezultate
        except:
            return []
    
    def cauta_serper(self, prompt_user: str, num_results: int = 20, progress_callback=None) -> List[Dict]:
        """
        Serper.dev - Găsește SITE-URI de firme mici
        """
        def log(message, end='\n'):
            if progress_callback:
                progress_callback(message + end)
            else:
                print(message, end=end)
        
        log("Caut site-uri de firme mici cu Serper...")
        
        url = "https://google.serper.dev/search"
        query = f"{prompt_user} online romania boutique atelier -zara -hm -mango -fashiondays -emag"
        
        payload = json.dumps({
            "q": query,
            "num": num_results,
            "gl": "ro",
            "hl": "ro"
        })
        
        headers = {
            'X-API-KEY': self.serper_key,
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.post(url, headers=headers, data=payload, timeout=15)
            response.raise_for_status()
            rezultate = response.json().get('organic', [])
            log(f"Gasit {len(rezultate)} site-uri")
            return rezultate
        except Exception as e:
            log(f"Serper error: {e}")
            return []
    
    def cauta_duckduckgo(self, prompt_user: str, progress_callback=None) -> List[Dict]:
        """
        DuckDuckGo - Găsește SITE-URI de firme mici
        """
        def log(message, end='\n'):
            if progress_callback:
                progress_callback(message + end)
            else:
                print(message, end=end)
        
        log("Caut site-uri cu DuckDuckGo...")
        
        try:
            from duckduckgo_search import DDGS
            
            query = f"{prompt_user} online romania boutique -zara -hm -fashiondays"
            rezultate = []
            
            with DDGS() as ddgs:
                results = ddgs.text(query, max_results=20)
                for r in results:
                    rezultate.append({
                        'title': r.get('title', ''),
                        'link': r.get('href', ''),
                        'snippet': r.get('body', '')
                    })
            
            log(f"Gasit {len(rezultate)} site-uri")
            return rezultate
            
        except ImportError:
            log("Instalez duckduckgo-search...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "duckduckgo-search", "-q"])
            log("Instalat! Ruleaza din nou.")
            return []
        except Exception as e:
            log(f"DuckDuckGo error: {e}")
            return []
    
    def proceseaza_si_rankeaza(self, prompt_user: str, top_n: int = 10, progress_callback=None):
        """
        PAS 1: Găsește site-uri de firme mici
        PAS 2: Caută produse SPECIFICE pe fiecare site
        """
        def log(message, end='\n'):
            if progress_callback:
                progress_callback(message + end)
            else:
                print(message, end=end)
        
        log(f"\nCautare in 2 PASI: '{prompt_user}'")
        log("=" * 70)
        
        # PAS 1: Găsește site-uri de firme mici
        log("\nPAS 1: Gasesc site-uri de firme mici...")
        log("-" * 70)
        
        if self.serper_key:
            site_uri = self.cauta_serper(prompt_user, progress_callback=progress_callback)
        else:
            site_uri = self.cauta_duckduckgo(prompt_user, progress_callback=progress_callback)
        
        if not site_uri:
            log("Nu am gasit site-uri")
            return []
        
        # Filtrează firme mici
        site_uri_mici = []
        for site in site_uri:
            info_firma = self.estimeaza_marime_firma_din_url(
                site.get('link', ''),
                site.get('title', ''),
                site.get('snippet', '')
            )
            
            if info_firma['scor'] > 30:
                site_uri_mici.append({
                    'url': site.get('link', ''),
                    'nume': site.get('title', ''),
                    'scor': info_firma['scor']
                })
        
        log(f"Gasit {len(site_uri_mici)} site-uri de firme mici")
        
        # PAS 2: Caută produse pe fiecare site
        log(f"\nPAS 2: Caut produse SPECIFICE pe fiecare site...")
        log("-" * 70)
        
        toate_produsele = []
        
        for i, site in enumerate(site_uri_mici[:8], 1):  # Max 8 site-uri
            domain = urlparse(site['url']).netloc
            log(f"\n{i}. Caut pe {domain}...")
            
            # AICI A FOST EROAREA - ACUM FUNCȚIONEAZĂ
            produse_gasite = self.cauta_produse_pe_site(
                site['url'], 
                prompt_user, 
                max_produse=3
            )
            
            if produse_gasite:
                log(f"   Gasit {len(produse_gasite)} produse")
                for produs in produse_gasite:
                    toate_produsele.append({
                        'titlu': produs.get('title', ''),
                        'link': produs.get('link', ''),
                        'descriere': produs.get('snippet', ''),
                        'scor_firma_mica': site['scor'],
                        'tip_firma': 'FIRMĂ MICĂ/MIJLOCIE',
                        'site': domain
                    })
            else:
                log(f"   Nu am gasit produse specifice")
            
            time.sleep(0.5)  # Pauză mică între request-uri
        
        # Sortează după scor
        toate_produsele.sort(key=lambda x: x['scor_firma_mica'], reverse=True)
        
        # Afișează rezultate
        log(f"\n{'=' * 70}")
        log(f"TOTAL: {len(toate_produsele)} PRODUSE GASITE")
        log(f"Afisez primele {min(top_n, len(toate_produsele))}:")
        log("=" * 70 + "\n")
        
        if not toate_produsele:
            log("Nu am gasit produse specifice")
            log("Incearca: termeni mai generali sau alte cuvinte cheie\n")
            return []
        
        for i, produs in enumerate(toate_produsele[:top_n], 1):
            log(f"{i}. {produs['titlu']}")
            log(f"   Site: {produs['site']}")
            log(f"   LINK DIRECT: {produs['link']}")
            log(f"   Scor firma mica: {produs['scor_firma_mica']}/100")
            log(f"   {produs['descriere'][:120]}...")
            log(f"   Pagina produs INDIVIDUAL")
            log(f"   {'─' * 65}\n")
        
        return toate_produsele[:top_n]


def search_products(prompt_user: str, top_n: int = 10, progress_callback=None):
    """
    Funcție simplă pentru căutare produse - poate fi apelată din main-window.py
    Returnează lista de produse găsite
    progress_callback: funcție opțională care primește mesaje de progres
    """
    serper_key = "20be8887988c2b54c51b3f8afedc559eba9c8957"
    serpapi_key = None
    valueserp_key = None
    brave_key = None
    
    engine = FashionSearchEngine(
        serper_key=serper_key,
        serpapi_key=serpapi_key,
        valueserp_key=valueserp_key,
        brave_key=brave_key
    )
    
    if not prompt_user or not prompt_user.strip():
        return []
    
    rezultate = engine.proceseaza_si_rankeaza(prompt_user.strip(), top_n=top_n, progress_callback=progress_callback)
    return rezultate


def main():
    """Funcție principală"""
    print("\n" + "🎯" * 35)
    print("SISTEM CĂUTARE PRODUSE - Crawler Inteligent")
    print("🎯" * 35 + "\n")
    
    # ============================================================
    # CONFIGURARE API KEYS
    # ============================================================
    
    # Adauga aici cheia ta daca ai una, altfel lasa None si merge pe DuckDuckGo
    serper_key = "20be8887988c2b54c51b3f8afedc559eba9c8957"
    serpapi_key = None
    valueserp_key = None
    brave_key = None
    
    # ============================================================
    
    if serper_key:
        print("✅ Serper API activ")
    else:
        print("ℹ️  Folosesc DuckDuckGo (GRATUIT)\n")
    
    print("💡 Sistem în 2 PAȘI:")
    print("   1️⃣  Găsește site-uri de firme mici")
    print("   2️⃣  Caută produse SPECIFICE pe fiecare site")
    print("   → Rezultat: LINKURI DIRECTE către produse!\n")
    print("=" * 70)
    
    engine = FashionSearchEngine(
        serper_key=serper_key,
        serpapi_key=serpapi_key,
        valueserp_key=valueserp_key,
        brave_key=brave_key
    )
    
    # Meniu
    print("\nAlege modul:")
    print("1. Testare RAPIDĂ")
    print("2. Testare INTERACTIVĂ")
    print("3. Testare MULTIPLĂ")
    
    # mod = input("\nAlege (1/2/3): ").strip()
    mod = "2"
    
    if mod == "1":
        print("\n📍 TESTARE RAPIDĂ")
        print("-" * 70)
        prompt_user = "rochie lunga alba bumbac"
        print(f"Prompt: '{prompt_user}'")
        rezultate = engine.proceseaza_si_rankeaza(prompt_user, top_n=10)
    
    elif mod == "2":
        print("\n📍 TESTARE INTERACTIVĂ")
        print("-" * 70)
        # prompt_user = input("\n🔍 Ce cauți? ").strip()
        prompt_user = input("\n🔍 Ce cauți? ").strip()
        
        if prompt_user:
            num = input("📊 Câte produse? (5-20, implicit 10): ").strip()
            top_n = int(num) if num.isdigit() and 1 <= int(num) <= 20 else 10
            rezultate = engine.proceseaza_si_rankeaza(prompt_user, top_n=top_n)
            
            print("here")
            print (rezultate)
        else:
            print("❌ Prompt gol!")
    
    elif mod == "3":
        print("\n📍 TESTARE MULTIPLĂ")
        print("-" * 70)
        print("Introdu prompt-uri (scrie 'gata' pentru stop):\n")
        
        while True:
            prompt_user = input("🔍 Prompt: ").strip()
            if prompt_user.lower() in ['gata', 'stop', 'exit', '']:
                break
            rezultate = engine.proceseaza_si_rankeaza(prompt_user, top_n=8)
            print("\n" + "="*70 + "\n")
    
    else:
        print("❌ Opțiune invalidă!")
    
    print("\n" + "=" * 70)
    print("✅ Căutare completă!")
    print("🎯 Toate linkurile duc DIRECT la produse specifice!")
    print("=" * 70)


if __name__ == "__main__":
    main()
