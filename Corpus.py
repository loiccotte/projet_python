import pandas as pd
from datetime import datetime
from Document import Document
from Auteur import Auteur
import re
import pandas as pd
import pickle

def supprimer_balises(texte):
    return re.sub(r"<[^>]*>", " ", texte)


def nettoyer_texte(texte):
    texte = supprimer_balises(texte).lower()
    texte = re.sub(r"\n", " ", texte)
    texte = re.sub(r"[^a-z ]", " ", texte)
    return texte


class Corpus:
    _instance = None

    def __new__(cls, nom="Corpus"):
        if cls._instance is None:
            cls._instance = super(Corpus, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, nom="Corpus"):
        if self._initialized:
            return
        self.nom = nom
        self.auteur = {}
        self.id2doc = {}
        self.ndoc = 0
        self.naut = 0
        self.texte_complet = None
        self._initialized = True

    def add(self, doc):
        doc_id = self.ndoc
        self.id2doc[doc_id] = doc
        self.ndoc += 1

        noms_auteurs = [a.strip() for a in doc.auteur.split(",") if a.strip()]
        for nom_aut in noms_auteurs:
            if nom_aut not in self.auteur:
                self.auteur[nom_aut] = Auteur(nom_aut)
                self.naut += 1
            self.auteur[nom_aut].add(doc_id, doc)

    def show_by_date(self, n=5):
        docs_tries = sorted(self.id2doc.values(), key=lambda d: d.date, reverse=True)
        print(f"documents les plus récents du corpus '{self.nom}'")
        for doc in docs_tries[:n]:
            print(
                f"[{doc.date.strftime('%Y-%m-%d')}] {doc.titre} ({doc.auteur}) - {doc.getType()}"
            )

    def show_by_title(self, n=5):
        docs_tries = sorted(self.id2doc.values(), key=lambda d: d.titre.lower())
        print(f"premiers documents par ordre alphabétique")
        for doc in docs_tries[:n]:
            print(
                f"{doc.titre} - {doc.auteur} ({doc.date.strftime('%Y-%m-%d')}) - {doc.getType()}"
            )

    def __repr__(self):
        return f"Corpus '{self.nom}' : {self.ndoc} documents, {self.naut} auteurs"

    def save(self, chemin_fichier):
        data = []
        for doc_id, doc in self.id2doc.items():
            data.append(
                {
                    "id": doc_id,
                    "titre": doc.titre,
                    "auteur": doc.auteur,
                    "date": doc.date.strftime("%Y-%m-%d %H:%M:%S"),
                    "url": doc.url,
                    "texte": doc.texte,
                }
            )
        df = pd.DataFrame(data)
        df.to_csv(chemin_fichier, sep="\t", index=False)
        print(f"Corpus '{self.nom}' sauvegardé dans '{chemin_fichier}'.")

    def load(self, chemin_fichier):
        df = pd.read_csv(chemin_fichier, sep="\t")
        self.auteur = {}
        self.id2doc = {}
        self.ndoc = 0
        self.naut = 0

        for _, row in df.iterrows():
            date_obj = datetime.strptime(str(row["date"]), "%Y-%m-%d %H:%M:%S")
            doc = Document(
                titre=str(row["titre"]),
                auteur=str(row["auteur"]),
                date=date_obj,
                url=str(row["url"]),
                texte=str(row["texte"]),
            )
            self.add(doc)
        print(
            f"Corpus '{self.nom}' rechargé : {self.ndoc} documents, {self.naut} auteurs."
        )

    def search(self, mot_cle):
        mots = [mot_cle]

        if self.texte_complet == None:
            self.texte_complet = "".join([doc.texte for doc in self.id2doc.values()])

        for m in re.finditer(mot_cle, self.texte_complet, re.IGNORECASE):
            print(m.group())
            mots.append(m.group())
        return len(mots)

    def concorde(self, mot_cle):
        phrases = {}
        n = 0

        if self.texte_complet == None:
            self.texte_complet = "".join([doc.texte for doc in self.id2doc.values()])

        for m in re.finditer(mot_cle, self.texte_complet, re.IGNORECASE):
            g = max(self.texte_complet.rfind(p, 0, m.start()) for p in ".!?") + 1
            fin = re.search(r"[.!?]", self.texte_complet[m.end() :])
            d = m.end() + fin.start() + 1 if fin else len(self.texte_complet)

            contexte = self.texte_complet[g:d].strip()

            print("Contexte : ", contexte)
            print(m.group())

            phrases[n] = {
                "gauche": self.texte_complet[g : m.start()].strip(),
                "texte": m.group(),  # note : mot_cle ici renverrait le mot cle sans prise en compte de la case trouvé dans le texte
                "droite": self.texte_complet[m.end() : d].strip(),
            }
            n += 1

        return pd.DataFrame.from_dict(
            phrases, orient="index", columns=["gauche", "texte", "droite"]
        )

    def stats(self, n=5):
        vocab = set()
        occurences = {}
        docs = {}

        for doc in self.id2doc.values():
            texte = nettoyer_texte(doc.texte)
            mots = texte.split()

            # un exemplaire de chaque mot dans le vocab
            vocab.update(mots)

            # occurence de chaque mots dans l'ensemble des documents
            for mot in mots:
                if mot in occurences:
                    occurences[mot] = occurences[mot] + 1
                else:
                    occurences[mot] = 1

            # nombre de documents ou le mot est présent
            for mot in set(mots):
                if mot in docs:
                    docs[mot] = docs[mot] + 1
                else:
                    docs[mot] = 1
        print(f"Le corpus compte {len(vocab)} mots différents")
        classement_mots = sorted(occurences, key=occurences.get, reverse=True)
        print(f"Les {n} mots les plus fréquents : ")

        for mot in classement_mots[:n]:
            print(f"{mot} : {occurences[mot]} apparitions")
    def save_pickle(self, chemin_fichier):
        with open(chemin_fichier, "wb") as f:
            pickle.dump(self, f)
        print(f"Corpus '{self.nom}' sauvegardé dans '{chemin_fichier}'.")

    @classmethod
    def load_pickle(cls, chemin_fichier):
        with open(chemin_fichier, "rb") as f:
            obj = pickle.load(f)
        cls._instance = obj          # remet le singleton à jour
        return obj