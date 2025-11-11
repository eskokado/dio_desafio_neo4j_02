// === Query 1: Top artistas Rock/Pop (global)
// Objetivo: listar artistas mais ouvidos em Rock/Pop somando play_count em todas as escutas.
// Fonte: relações LISTENED_TO de qualquer usuário (reais ou fictícios) para gravações e artistas.
// Parâmetros: nenhum.
// Saída: artista, gênero, total de plays, ordenado desc.
MATCH (:User)-[l:LISTENED_TO]->(:Recording)-[:BY]->(a:Artist)-[:IN_GENRE]->(g:Genre)
WHERE g.name IN ['Rock','Pop']
RETURN a.name AS artista, g.name AS genero, sum(l.play_count) AS plays
ORDER BY plays DESC
LIMIT 20;

// === Query 2: Recomendação simples por gênero (evita já ouvidos)
// Objetivo: recomendar artistas populares em Rock/Pop que o usuário ainda não ouviu.
// Parâmetros: $userId (opcional). Se não definir, retorna apenas os top por gênero.
// Como usar no Neo4j Browser:
//   :param userId => 'user_000123'
// Saída: artista, gênero, score (popularidade somando play_count), ordenado desc.
MATCH (a:Artist)-[:IN_GENRE]->(g:Genre)
WHERE g.name IN ['Rock','Pop']
OPTIONAL MATCH (u:User {id:$userId})-[:LISTENED_TO]->(:Recording)-[:BY]->(a)
WITH a, g, count(u) AS ouviu
MATCH (:User)-[l:LISTENED_TO]->(:Recording)-[:BY]->(a)
WITH a, g, ouviu, sum(l.play_count) AS score
WHERE ouviu = 0
RETURN a.name AS artista, g.name AS genero, score
ORDER BY score DESC LIMIT 20;

// === Query 3: Similaridade de usuários (Jaccard por artistas) – requer APOC
// Objetivo: encontrar usuários semelhantes ao $userId medindo interseção/união de artistas ouvidos.
// Parâmetros: $userId obrigatório.
// Como usar no Neo4j Browser:
//   :param userId => 'user_000123'
// Limiar: ajuste jaccard > 0.3 conforme densidade dos dados (ex.: 0.05 para grafos esparsos).
// Saída: userSimilar (id) e jaccard, ordenado desc.
MATCH (u:User {id:$userId})-[:LISTENED_TO]->(:Recording)-[:BY]->(a:Artist)
WITH u, collect(DISTINCT a) AS meus
MATCH (v:User)-[:LISTENED_TO]->(:Recording)-[:BY]->(b:Artist)
WITH u, v, meus, collect(DISTINCT b) AS deles
WITH u, v, apoc.coll.intersection(meus, deles) AS inter, apoc.coll.union(meus, deles) AS uni
WITH u, v, (size(inter)*1.0)/size(uni) AS jaccard
WHERE size(uni) > 0 AND jaccard > 0.3 AND v <> u
RETURN v.id AS userSimilar, jaccard
ORDER BY jaccard DESC LIMIT 10;

// === Query 4: Artistas emergentes (janela de 10 anos)
// Objetivo: listar artistas Rock/Pop com maior soma de plays no período dos últimos 10 anos.
// Parâmetros: nenhum (janela fixa); pode ajustar para 1 ano com duration('P1Y').
// Requisito: a propriedade l.last_play_at deve ter sido setada na ingestão.
// Saída: artista, gênero, plays_10y, ordenado desc.
MATCH (:User)-[l:LISTENED_TO]->(:Recording)-[:BY]->(a:Artist)-[:IN_GENRE]->(g:Genre)
WHERE g.name IN ['Rock','Pop'] AND l.last_play_at >= datetime() - duration('P10Y')
RETURN a.name AS artista, g.name AS genero, sum(l.play_count) AS plays_10y
ORDER BY plays_10y DESC LIMIT 20;
