import re

texte = "Alien (1979) est un film «culte» de Ridley Scott. Gladiator (2000) aussi ! ALIEN reste un classique."

print("1. re.finditer : trouver chaque occurrence et sa position")
for m in re.finditer(r"alien", texte, re.IGNORECASE):   # IGNORECASE : majuscules ou non
    print(m.group(), "trouvé entre", m.start(), "et", m.end())
    # avec les positions, on découpe un contexte autour du mot trouvé
    print("   contexte :", texte[max(0, m.start() - 10):m.end() + 10])

print("\n 2. re.sub : remplacer tout ce qui correspond au motif")
print(re.sub(r"\d", "#", texte))          # \d : un chiffre
print(re.sub(r"\d+", "ANNEE", texte))     # + : une ou plusieurs fois de suite
print(re.sub(r"[.!()]", " ", texte))      # [...] : UN caractère parmi ceux-là
print(re.sub(r"[^a-zA-Z ]", "", texte))   # [^...] : un caractère SAUF ceux-là
# Supprimer tout ce qui est entre « et », guillemets compris :
# «  puis des caractères qui ne sont pas »  (une ou plusieurs fois)  puis »
print(re.sub(r"«[^»]+»", "", texte))

print("\n 3. (optionnel) re.split : découper sur plusieurs séparateurs")
print(texte.split(" "))                   # split classique : un seul séparateur
print(re.split(r"[ .!()]+", texte))       # re.split : n'importe lequel de ces caractères
