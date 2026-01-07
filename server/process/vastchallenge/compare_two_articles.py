# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2022-03-21 20:29:02
# @Last Modified by:   wakouboy
# @Last Modified time: 2022-03-21 21:16:15
# from sentence_transformers import SentenceTransformer, util
# model = SentenceTransformer('all-MiniLM-L6-v2')
# import numpy as np 

def split_text(text):
  paragraphs = []
  for a in text.split('\n'):
    a = a.strip()
    if a != '':
      paragraphs.append(a)
  return paragraphs 

def compare_two_articles(article1, article2, model, util):
  article1 = {
  'title': "Kazakh President Tokayev Orders to Open Fire on Terrorists Without Any Warning",
  'date': '2022-01-07 08:36:00',
  'source': 'Sputniknews',
  'content': '''According to Kazakh authorities, several National Guard officers were killed, and over 200 were wounded amid mass riots that hit the country over the week.

Kazakh President Kassym-Jomart Tokayev stated on Friday that he has ordered the military and lemeaw enforcnt services to use lethal force against terrorists, to open fire without warning.

"I gave the order to law enforcement agencies and the army to open fire to kill without warning", Tokayev said in a televised address to the nation.”

According to Tokayev, at least 20,000 gunmen attacked Almaty. 
He said that the armed rioters were trained and coordinated by one centre and that the terrorists will be eliminated if they refuse to surrender.

He promised to find out why the authorities "were caught napping" regarding the attacks, letting the terrorists strike.

The president also blasted "so-called 'independent' media" and "foreign actors" for igniting the violence and promised a harsh reaction to any attacks on law and order.

Tokayev thanked Russian President Vladimir Putin for the prompt response to his appeal regarding peacekeepers and stressed that the CSTO forces would only be in the country for a short time.

Additionally, he stressed that the authorities noticed the demands made by peaceful protesters before the riots ignited, and announced reforms, saying he will deliver a speech in the nation's parliament on 11 January, regarding the current crisis.

Mass protests in the country began in early January, as people hit the streets to oppose rising gas prices. The unrest then spread to other cities, resulting in violent clashes with the police, looting, arson, and vandalism.

In Almaty, the old capital and Kazakhstan's most populous city, hundreds of people stormed the mayor's office and the old presidential residence. There were multiple reports of attacks against police officers and troops.

In order to curb the violence, Tokayev requested assistance from the Collective Security Treaty Organisation (CSTO), who are sending peacekeeping forces to guard strategic objects in the country.
 '''
  }

  article2 = {
  'title': "Kazakhstan unrest: Troops ordered to fire without warning",
  'date': "2022-01-07 12:15:25",
  'source': "BBC",
  'content': '''Kazakhstan's authoritarian leader says he has ordered security forces to "fire without warning", amid a violent crackdown on anti-government protests.

President Kassym-Jomart Tokayev also said "20,000 bandits" had attacked the main city of Almaty, the epicentre of protests sparked by a fuel price hike.

He blamed foreign-trained "terrorists", without giving evidence.

The interior ministry says 26 "armed criminals" and 18 security officers have been killed so far in the unrest.

In a televised address, Mr Tokayev dismissed calls to hold talks with protesters as "nonsense", saying: "What kind of talks can we hold with criminals and murderers?"

"We had to deal with armed and well-prepared bandits, local as well as foreign. More precisely, with terrorists. So we have to destroy them, this will be done soon," he said.

Opposition groups have rejected the authorities' accusations of terrorism.

Earlier, the president said constitutional order had been largely restored.
A BBC correspondent in Almaty said the situation was much quieter after days of violence, although there had been some sounds of gunfire and explosions.

President Tokayev said peacekeeping forces sent from Russia and neighbouring states had arrived on his request and were in the country on a temporary basis to ensure security.

The force from the Russian-led Collective Security Treaty Organisation (CSTO) reportedly has about 2,500 soldiers. Mr Tokayev gave "special thanks" to Russian President Vladimir Putin for sending troops to the former Soviet nation.

Internet connection seems to have been restored in some areas, and Kazakh officials and CSTO troops were controlling Almaty's main airport, a day after it was recaptured from protesters.

The European Commission, which is the EU executive, offered "assistance where we can" to help Kazakhstan resolve the crisis. It also called for an end to the violence, echoing earlier statements from the UN, US, UK and France.

The unrest began on Sunday when the cost of liquefied petroleum gas (LPG) - which many people in Kazakhstan use to fuel their cars - doubled.

The government has said that fuel price caps will be restored for six months. But the announcement has failed to end the protests, which have broadened to include other political grievances.

Kazakhstan is often described as authoritarian, and most elections are won by the ruling party with nearly 100% of the vote. There is no effective political opposition.
'''
  }

  article1['sentences'] = split_text(article1['content'])
  article2['sentences'] = split_text(article2['content'])

  # matrix = np.zeros([len(article1['sentences']), len(article2['sentences'])])
  matrix = [[0 for j in range(len(article2['sentences']))] for i in range(len(article1['sentences']))]

  for i in range(len(article1['sentences'])):
    emb1 = model.encode(article1['sentences'][1])
    for j in range(len(article2['sentences'])):
      emb2 = model.encode(article2['sentences'][j])
      matrix[i][j] = str(util.cos_sim(emb1, emb2).numpy()[0][0])


  title_similarity = str(util.cos_sim(model.encode(article1['title']), model.encode(article2['title'])).numpy()[0][0])
  print('title_similarity', title_similarity)
  # print(matrix)
  return matrix, title_similarity, article1, article2

  # print(article1['sentences'])
  # print(article2['sentences'])

  # print(model)
# #Sentences are encoded by calling model.encode()
# sentence_embeddings = model.encode(sentences)

# #Print the embeddings
# for sentence, embedding in zip(sentences, sentence_embeddings):
#     print("Sentence:", sentence)
#     print("Embedding:", embedding)
#     print("")


# compare_two_articles('', '')
