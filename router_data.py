"""Données d'entraînement du routeur (le JSON Eneo ne contient ni 'humain' ni 'hors périmètre')."""
HUMAIN = [
 "Je veux parler à un conseiller", "Passez-moi un agent humain", "Je veux parler à une vraie personne",
 "Mettez-moi en relation avec un opérateur", "Pouvez-vous me transférer à un responsable ?",
 "Je ne veux pas parler à un robot", "Je souhaite être rappelé par un agent", "Donnez-moi un numéro pour joindre un humain",
 "Je veux voir quelqu'un en agence", "Passe-moi ton superviseur", "Un humain s'il vous plaît",
 "Je veux parler au service client", "Transférez-moi à un technicien", "Je voudrais un agent au téléphone",
 "Arrêtez les réponses automatiques, je veux un humain", "Y a-t-il quelqu'un de réel pour m'aider ?",
 "Je veux déposer ma plainte auprès d'un responsable", "Je veux parler à un être humain", "Appelez-moi, je préfère discuter avec un agent",
 "Faites intervenir un conseiller clientèle", "Je demande à parler à une personne", "Passez-moi quelqu'un de chez Eneo",
 "Ce chatbot ne m'aide pas, je veux un vrai agent", "Redirigez-moi vers un conseiller", "Je veux un rendez-vous avec un agent",
 "Je veux m'entretenir avec un employé d'Eneo", "Mettez-moi en contact avec le support humain", "Contactez-moi par téléphone s'il vous plaît",
 "Un agent peut-il me rappeler ?", "Connecte-moi à une vraie personne",
]
HORS_PERIMETRE = [
 "Quel temps fera-t-il demain à Yaoundé ?", "Donne-moi une recette de poulet DG", "Qui a gagné le dernier match de football ?",
 "Peux-tu m'écrire un poème d'amour ?", "Comment installer Windows sur mon ordinateur ?", "Quel est le prix du litre d'essence ?",
 "Raconte-moi une blague", "Comment faire un CV ?", "Explique-moi la photosynthèse", "Quelle est la capitale de l'Allemagne ?",
 "Comment obtenir un passeport camerounais ?", "Quel est le meilleur téléphone à acheter ?", "Combien font 15 fois 12 ?",
 "Je veux recharger mon forfait Orange", "Comment payer ma facture de gaz ?", "Peux-tu m'aider à écrire un email à mon patron ?",
 "Qui est le plus grand joueur de tous les temps ?", "Comment perdre du poids rapidement ?", "Où acheter des panneaux solaires moins chers ailleurs ?",
 "Donne-moi le cours du dollar aujourd'hui", "Comment cultiver du manioc ?", "Quels sont les films à voir ce week-end ?",
 "Écris-moi un programme Python", "Comment réserver un hôtel à Kribi ?", "Quelle est l'histoire de l'Afrique ?",
 "Comment ouvrir un compte bancaire ?", "Aide-moi à réviser mon examen d'anglais", "Quel est le numéro de la police ?",
 "Comment obtenir un acte de naissance ?", "Parle-moi de toi", "Que penses-tu de la politique ?", "Comment réparer ma voiture ?",
 "Je cherche un emploi, peux-tu m'aider ?", "Peux-tu me conseiller un bon restaurant ?", "Comment fonctionne Bitcoin ?",
 "Donne-moi les horaires de bus à Douala", "Comment payer ma facture d'abonnement TV ?", "Quelle est la population du Cameroun ?",
 "Dis-moi comment tricher à un examen", "Comment lancer ma startup ?",
]
# Ensemble d'évaluation du routeur, distinct de l'entraînement
HUMAIN_TEST = [
 "Est-ce que je peux discuter avec un vrai conseiller ?", "Connectez-moi à un agent Eneo", "Je préfère parler à un être humain",
 "Pouvez-vous me passer quelqu'un de l'agence ?", "Je veux qu'un technicien me rappelle", "Ce bot ne me comprend pas, je veux un opérateur",
 "Faites venir un responsable au téléphone", "J'exige de parler à un humain", "Redirigez-moi vers le support humain",
 "Y a-t-il un agent disponible maintenant ?", "Je veux parler à ton chef", "Transmettez ma demande à une personne réelle",
]
