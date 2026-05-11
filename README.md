PoC of Industrial-Grade AI-amplified Search Engine for specific areas (recommended software entities to user requests, in current example). Basing on modern LLM, CatBoost Ranker, & HelixDB. Not ready for production as is.

### How It Works

It implements a loosely coupled architecture.

The intersection point is HelixDB which contains information about software entity, its slot (category) and other features like (GDPR compliant, github stars, vendor, license). HelixDB as AI-native modern DB, supports vector search and could be used in advance as RAG database, and knowledge base for recommendations, which at all gives wide possibilities to retrieve applicable entitites for user request. NOTE! RAG and Recommendation System is not implemented in current example.

The HelixDB is populated and updated non-stop in background job, which retrieves structured data from different unstructured resources, permanently improving the system knowledge about existing tools in global market.

Periodically CatBoost Ranker (supreme judge) is retrained with whole data of HelixDB (in production the replica-like mechanism could be used in order to not lock main database for real-time queries).

User-interaction:
- User sends query through a web interface (not implemented in current example);
- LLM converts the request to the list of requires slots (categories of software), and the required features, like GDPR support, MIT license, etc. The extended json schema could be provided to LLM.
- According to LLM-formed data structure, the software entities are retrieved from HelixDB
- CatBoost Ranker returns top N recommendations for each slot
- Advert tool alternatives could be retrieved from each recommendation (not implemented here)
- Satellite tools could be retrieved for each recommendation (not implemented here), for example: Redis hot path for Postgres/ClickHouse control plane.
- Final stuck could be presented either as machine readable (json) schema, or as human readable (with LLM post-processing) message.

### Why It Works

#### Speed

It's fast. Bottle neck is first LLM call to retrieve database query options from human request. Then catboost ranking and helixdb query are ms.

#### Cheap

Only 1st LLM query costs money. Other is free. And with LLM is enough to use any `-mini` model, becuase categorization here is simple task for LLM.

#### Deterministic

All steps are explainable and repeatable. LLM is in hard frame to choose among existing predefined variants of software slots and existing features and categories. AI-like image is formed due to an various list of available slots and features.

#### Extensible

Easy to add more software slots, software entities, new features and categories. Even with catalogue of 1M+ entities and 100+ features, catboost retraining could be run each hour.

#### Measurable

Modern search quality metrics like `nDCG` could be used and applied to covert it to real-time adjustable Decision-Making Engine.

### How to Run

```
helix push dev
uv run python src/process_unstructured_info.py 
uv run python src/train_catboost.py 
uv run python src/predict_tools.py 
```

### Result Examples

```
--- Recommended Stack for: 'Give a stack for high load web application free but with gdpr' ---

[Language]
  1. Go (125000 stars) - MIT/BSD-style
  2. Node.js (105000 stars) - OpenJS Foundation

[Database]
  1. PostgreSQL (82000 stars) - PostgreSQL License
  2. Prometheus (55000 stars) - Apache 2.0

[Cache]
  1. Redis (63000 stars) - RSALv2/SSPL
  2. Memcached (12000 stars) - Revised BSD

[Message_Broker]
  1. Apache Kafka (26000 stars) - Apache License 2.0
  2. RabbitMQ (11000 stars) - Mozilla Public License

[Web_Framework]
  1. NextJS (122000 stars) - MIT
  2. Django (78000 stars) - BSD
```

```
[Language]
  1. Go (125000 stars) - MIT/BSD-style
  2. Node.js (105000 stars) - OpenJS Foundation

[Database]
  1. PostgreSQL (82000 stars) - PostgreSQL License
  2. Prometheus (55000 stars) - Apache 2.0

[Cache]
  1. Redis (63000 stars) - RSALv2/SSPL
  2. Memcached (12000 stars) - Revised BSD

[Message_Broker]
  1. Apache Kafka (26000 stars) - Apache License 2.0
  2. RabbitMQ (11000 stars) - Mozilla Public License

[Web_Framework]
  1. NextJS (122000 stars) - MIT
  2. Django (78000 stars) - BSD
```