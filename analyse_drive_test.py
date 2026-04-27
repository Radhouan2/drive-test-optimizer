"""
Analyseur Drive Test - Version adaptative
Détecte automatiquement les noms de colonnes
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import argparse
import os

class DriveTestAnalyzer:
    def __init__(self, csv_file):
        self.df = pd.read_csv(csv_file)
        self.nom_fichier = os.path.basename(csv_file)
        
        # Détection automatique des colonnes
        self.colonnes = self._detecter_colonnes()
        
    def _detecter_colonnes(self):
        """Trouve automatiquement les bonnes colonnes"""
        colonnes = {}
        
        # Cherche la colonne Longitude
        for col in self.df.columns:
            col_lower = col.lower()
            if 'lon' in col_lower or 'long' in col_lower or 'x' == col_lower:
                colonnes['longitude'] = col
            if 'lat' in col_lower or 'y' == col_lower:
                colonnes['latitude'] = col
            if 'rsrp' in col_lower or 'rxlev' in col_lower or 'level' in col_lower or 'signal' in col_lower:
                colonnes['rsrp'] = col
            if 'sinr' in col_lower or 'snr' in col_lower or 'c_n' in col_lower or 'quality' in col_lower:
                colonnes['sinr'] = col
            if 'cqi' in col_lower:
                colonnes['cqi'] = col
        
        # Si certaines colonnes n'ont pas été trouvées, on affiche les noms disponibles
        if not colonnes:
            print("\n⚠️ Colonnes disponibles dans votre fichier :")
            for i, col in enumerate(self.df.columns):
                print(f"   {i}: '{col}'")
            print("\nVeuillez me dire quelles colonnes correspondent à : RSRP, SINR, Longitude, Latitude")
            print("Exemple : RSRP = 'rxlev', SINR = 'quality', Longitude = 'lon', Latitude = 'lat'")
            raise Exception("Colonnes non détectées")
        
        print(f"\n✅ Colonnes détectées :")
        for key, val in colonnes.items():
            print(f"   {key} → '{val}'")
        
        return colonnes
    
    def calcul_kpis(self):
        """Calcule les KPIs radio avec adaptation automatique"""
        kpis = {}
        
        # Récupération des colonnes
        rsrp_col = self.colonnes.get('rsrp')
        sinr_col = self.colonnes.get('sinr')
        cqi_col = self.colonnes.get('cqi')
        
        # Vérification et calcul
        if rsrp_col:
            kpis['moyenne_RSRP'] = self.df[rsrp_col].mean()
            pct_mauvaise = (self.df[rsrp_col] < -110).mean() * 100
            pct_tres_mauvaise = (self.df[rsrp_col] < -120).mean() * 100
            kpis['pct_mauvaise_couverture'] = pct_mauvaise
            kpis['pct_tres_mauvaise'] = pct_tres_mauvaise
        else:
            kpis['moyenne_RSRP'] = None
            kpis['pct_mauvaise_couverture'] = None
        
        if sinr_col:
            kpis['moyenne_SINR'] = self.df[sinr_col].mean()
            pct_bon = (self.df[sinr_col] > 15).mean() * 100
            pct_interf = (self.df[sinr_col] < 5).mean() * 100
            kpis['pct_bon_signal'] = pct_bon
            kpis['pct_interference'] = pct_interf
        else:
            kpis['moyenne_SINR'] = None
        
        if cqi_col:
            kpis['moyenne_CQI'] = self.df[cqi_col].mean()
            kpis['debit_moyen_Mbps'] = (self.df[cqi_col] / 15) * 150
            kpis['debit_5percentile'] = np.percentile((self.df[cqi_col] / 15) * 150, 5)
        else:
            kpis['moyenne_CQI'] = None
        
        return kpis
    
    def generer_rapport(self):
        """Génère un rapport lisible"""
        kpis = self.calcul_kpis()
        
        rapport = f"""
╔══════════════════════════════════════════════════════════════╗
║     RAPPORT D'ANALYSE DRIVE TEST - {self.nom_fichier}
╚══════════════════════════════════════════════════════════════╝

📊 INDICATEURS CLÉS (KPIs)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        if kpis.get('moyenne_RSRP') is not None:
            rapport += f"• RSRP moyen : {kpis['moyenne_RSRP']:.1f} dBm\n"
        
        if kpis.get('moyenne_SINR') is not None:
            rapport += f"• SINR moyen : {kpis['moyenne_SINR']:.1f} dB\n"
        
        if kpis.get('moyenne_CQI') is not None:
            rapport += f"• CQI moyen : {kpis['moyenne_CQI']:.1f}/15\n"
            rapport += f"• Débit moyen estimé : {kpis['debit_moyen_Mbps']:.1f} Mbps\n"
        
        rapport += """
📡 QUALITÉ DE COUVERTURE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        if kpis.get('pct_mauvaise_couverture') is not None:
            rapport += f"• Mauvaise couverture (<-110 dBm) : {kpis['pct_mauvaise_couverture']:.1f}%\n"
            rapport += f"• Très mauvaise (<-120 dBm) : {kpis['pct_tres_mauvaise']:.1f}%\n"
        
        if kpis.get('pct_bon_signal') is not None:
            rapport += f"• Bon signal (SINR > 15 dB) : {kpis['pct_bon_signal']:.1f}%\n"
            rapport += f"• Interférences (SINR < 5 dB) : {kpis['pct_interference']:.1f}%\n"
        
        rapport += """
📈 RECOMMANDATIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        if kpis.get('pct_mauvaise_couverture') and kpis['pct_mauvaise_couverture'] > 15:
            rapport += "• 🔧 Ajouter ou réorienter des cellules\n"
        if kpis.get('pct_interference') and kpis['pct_interference'] > 10:
            rapport += "• 📡 Revoir les paramètres de voisinage et PCI\n"
        
        rapport += "\n✅ Analyse terminée.\n"
        return rapport
    
    def generer_carte(self):
        """Génère une carte si les coordonnées existent"""
        lon_col = self.colonnes.get('longitude')
        lat_col = self.colonnes.get('latitude')
        rsrp_col = self.colonnes.get('rsrp')
        
        if lon_col and lat_col:
            plt.figure(figsize=(10, 8))
            
            if rsrp_col:
                sc = plt.scatter(self.df[lon_col], self.df[lat_col], 
                                c=self.df[rsrp_col], cmap='RdYlGn', s=20)
                plt.colorbar(sc, label='RSRP (dBm)')
            else:
                plt.scatter(self.df[lon_col], self.df[lat_col], s=20)
            
            plt.xlabel('Longitude')
            plt.ylabel('Latitude')
            plt.title(f'Carte de couverture - {self.nom_fichier}')
            plt.savefig(f'carte_{self.nom_fichier.replace(".csv", "")}.png', dpi=150)
            plt.show()
            print(f"\n📸 Carte sauvegardée")
        else:
            print("\n⚠️ Pas de coordonnées trouvées pour la carte")

# ========== EXÉCUTION ==========
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Analyseur Drive Test')
    parser.add_argument('--fichier', type=str, required=True, help='Chemin CSV')
    args = parser.parse_args()
    
    analyzer = DriveTestAnalyzer(args.fichier)
    print(analyzer.generer_rapport())
    analyzer.generer_carte()