from Corpus import Corpus, nettoyer_texte
from collections import Counter
from scipy.sparse import csr_matrix
import numpy as np
import pandas as pd
from tqdm import tqdm


class SearchEngine:
    def __init__(self, corpus):
        self.corpus = corpus
        self.vocab = {}
        self.idf = None
        self.mat_TF = None
        self.mat_TFxIDF = None
        self.normes_docs = None

        self._construire_matrices()

    def _construire_matrices(self):
        mots_uniques = set()
        for doc in self.corpus.id2doc.values():
            mots_uniques.update(nettoyer_texte(doc.texte).split())

        mots_tries = sorted(mots_uniques)
        self.vocab = {
            mot: {"id": idx, "total_occ": 0, "nb_docs": 0}
            for idx, mot in enumerate(mots_tries)
        }
      
        ligne = []
        colonne = []
        occurence = []
        total_occ_corpus = Counter()
        nb_docs_corpus = Counter()

        for doc_id, doc in tqdm(self.corpus.id2doc.items(),total=self.corpus.ndoc, desc="Construction des matrices"):
            mots = nettoyer_texte(doc.texte).split()
            compteur = Counter(mots)
            total_occ_corpus.update(mots)
            nb_docs_corpus.update(set(mots))

            for mot, nb_occ in compteur.items():
                if mot in self.vocab:
                    ligne.append(doc_id)
                    colonne.append(self.vocab[mot]["id"])
                    occurence.append(nb_occ)

        for mot, infos in self.vocab.items():
            infos["total_occ"] = total_occ_corpus[mot]
            infos["nb_docs"] = nb_docs_corpus[mot]

        self.mat_TF = csr_matrix(
            (occurence, (ligne, colonne)),
            shape=(self.corpus.ndoc, len(self.vocab)),
            dtype=int
        )
   
        N = self.corpus.ndoc
        self.idf = np.array([np.log(N / infos["nb_docs"]) for infos in self.vocab.values()])
        self.mat_TFxIDF = self.mat_TF.multiply(self.idf).tocsr()


    

    def search(self, requete, n_docs=5):
        mots_req = nettoyer_texte(requete).split()
        tf_req = np.zeros(len(self.vocab), dtype=float)

        for mot in mots_req:
            if mot in self.vocab:
                tf_req[self.vocab[mot]["id"]] += 1.0

        vec_req = tf_req * self.idf
        norme_req = np.linalg.norm(vec_req)

        scores = []
        for doc_id in range(self.corpus.ndoc):
            if norme_req == 0:
                scores.append(0.0)
                continue

            ligne_doc = self.mat_TFxIDF[doc_id].toarray().ravel()
            norme_doc = np.linalg.norm(ligne_doc)

            if norme_doc == 0:
                scores.append(0.0)
            else:
                score = np.dot(ligne_doc, vec_req) / (norme_doc * norme_req)
                scores.append(float(score))

        scores = np.array(scores)
        meilleurs_ids = np.argsort(scores)[::-1][:n_docs]

        resultats = [
            {
                "id": int(doc_id),
                "titre": self.corpus.id2doc[doc_id].titre,
                "auteur": self.corpus.id2doc[doc_id].auteur,
                "score": float(scores[doc_id]),
            }
            for doc_id in meilleurs_ids
        ]

        return pd.DataFrame(resultats)


