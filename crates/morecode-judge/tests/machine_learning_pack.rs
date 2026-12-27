//! The shipped Machine learning pack (`packs/machine-learning-core/`): its seven topics, and each
//! lesson in its place with its cards and its quiz, as `docs/architecture/content.md` describes them.

mod lesson_pack_common;

use std::path::Path;

use lesson_pack_common::{a_topic, is_in_pictures, load, sections, topics};
use morecode_judge::pack::{self, Pack, Subject, visual_references};

/// A topic of the plan: its name, its overview, and the slug and title of its lessons in order.
type Topic = (
    &'static str,
    &'static str,
    &'static [(&'static str, &'static str)],
);

/// The whole plan, as "The Machine learning pack" in `docs/architecture/content.md` has it.
const PLAN: [Topic; 7] = [
    (
        "Foundations",
        "ml-foundations",
        &[
            ("learning-from-data", "Learning from data"),
            ("linear-regression", "Linear regression"),
            ("gradient-descent", "Gradient descent"),
            ("features", "Features"),
            ("data-splits-and-leakage", "Data splits and leakage"),
            ("overfitting", "Overfitting, bias and variance"),
            ("classification-metrics", "Precision, recall and thresholds"),
        ],
    ),
    (
        "Classical models",
        "classical-models",
        &[
            ("logistic-regression", "Logistic regression"),
            ("regularization", "Regularization"),
            ("decision-trees", "Decision trees"),
            ("random-forests", "Bagging and random forests"),
            ("gradient-boosting", "Gradient boosting"),
            ("neighbors-and-svms", "Nearest neighbors and SVMs"),
            ("clustering", "Clustering"),
            (
                "dimensionality-reduction",
                "PCA and dimensionality reduction",
            ),
        ],
    ),
    (
        "Deep learning",
        "deep-learning",
        &[
            ("neural-networks", "Neural networks"),
            ("backpropagation", "Backpropagation"),
            ("optimizers", "Optimizers and learning rates"),
            ("training-deep-networks", "Training deep networks"),
            ("convolutional-networks", "Convolutional networks"),
            ("transfer-learning", "Transfer learning and little data"),
            ("recurrent-networks", "Sequences and recurrent networks"),
        ],
    ),
    (
        "Language models",
        "language-models",
        &[
            ("tokens-and-embeddings", "Tokens and embeddings"),
            ("attention", "Attention"),
            ("transformer-block", "The transformer"),
            ("generating-text", "Generating text"),
            ("llm-inference", "Making LLMs fast"),
            ("pretraining-and-scaling", "Pretraining and scaling"),
            ("fine-tuning", "Fine-tuning and alignment"),
        ],
    ),
    (
        "LLM applications",
        "llm-applications",
        &[
            ("prompts-and-context", "Prompts and context"),
            ("vector-search", "Vector search"),
            (
                "retrieval-augmented-generation",
                "Retrieval-augmented generation",
            ),
            ("llm-evaluation", "Evaluating LLM systems"),
            ("ai-agents", "Tools and agents"),
            (
                "prompt-injection-and-guardrails",
                "Prompt injection and guardrails",
            ),
        ],
    ),
    (
        "ML in production",
        "ml-in-production",
        &[
            ("training-data-and-labels", "Training data and labels"),
            (
                "offline-and-online-evaluation",
                "Offline tests and A/B tests",
            ),
            ("training-serving-skew", "Training-serving skew"),
            ("model-serving", "Serving models"),
            ("monitoring-and-drift", "Monitoring and drift"),
            ("retraining-and-rollout", "Retraining and rollout"),
        ],
    ),
    (
        CASE_STUDIES,
        "ml-case-studies",
        &[
            ("design-fraud-detection", "Design fraud detection"),
            ("design-delivery-eta", "Design delivery time estimates"),
            ("design-recommendations", "Design video recommendations"),
            ("design-ad-click-prediction", "Design ad click prediction"),
            ("design-visual-search", "Design visual search"),
            ("design-content-moderation", "Design content moderation"),
            ("design-support-assistant", "Design a support assistant"),
            ("design-document-extraction", "Design document extraction"),
        ],
    ),
];

const CASE_STUDIES: &str = "Case studies";

/// What every machine learning case study goes through, in order (#652). They hold as soon as the
/// first case study lands.
const STEPS: [&str; 6] = [
    "Problem framing",
    "Metrics",
    "Data and features",
    "Model",
    "Serving and monitoring",
    "Deep dives",
];

/// Loading it checks that it is valid and teaches Machine learning from lessons.
fn pack() -> Pack {
    load("machine-learning-core", Subject::MachineLearning)
}

#[test]
fn the_plan_has_49_lessons_and_7_overviews_with_slugs_of_their_own() {
    let lessons: usize = PLAN.iter().map(|(_, _, lessons)| lessons.len()).sum();
    assert_eq!(lessons, 49);
    let mut slugs: Vec<&str> = PLAN
        .iter()
        .flat_map(|(_, overview, lessons)| {
            std::iter::once(*overview).chain(lessons.iter().map(|(slug, _)| *slug))
        })
        .collect();
    slugs.sort_unstable();
    slugs.dedup();
    assert_eq!(slugs.len(), 56);
}

/// Slugs are unique across packs, and the lessons of this plan are written while the other packs
/// grow: none of its pages may be taken by another shipped pack.
#[test]
fn no_other_shipped_pack_has_a_page_of_the_plan() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../packs");
    let planned: Vec<&str> = PLAN
        .iter()
        .flat_map(|(_, overview, lessons)| {
            std::iter::once(*overview).chain(lessons.iter().map(|(slug, _)| *slug))
        })
        .collect();
    for entry in std::fs::read_dir(&root).unwrap() {
        let dir = entry.unwrap().path();
        if !dir.is_dir() || dir.ends_with("machine-learning-core") {
            continue;
        }
        let other = pack::load(&dir).unwrap_or_else(|d| panic!("{}: {d:#?}", dir.display()));
        for page in &other.wiki {
            assert!(
                !planned.contains(&page.slug.as_str()),
                "{} has the page `{}` of the Machine learning plan",
                dir.display(),
                page.slug
            );
        }
    }
}

/// Language models build on Deep learning, and LLM applications on Language models.
#[test]
fn the_path_is_the_plan_with_foundations_first_and_the_case_studies_after_all_others() {
    let pack = pack();
    let planned = PLAN.map(|(name, ..)| name);
    assert_eq!(topics(&pack), planned);
    let (last, before) = planned.split_last().unwrap();
    assert_eq!((planned[0], *last), ("Foundations", CASE_STUDIES));
    for topic in &pack.roadmaps[0].roadmap.topics {
        assert_eq!(topic.group.as_deref(), Some(topic.name.as_str()));
        let after: &[&str] = match topic.name.as_str() {
            "Foundations" => &[],
            "Language models" => &["Deep learning"],
            "LLM applications" => &["Language models"],
            CASE_STUDIES => before,
            _ => &["Foundations"],
        };
        assert_eq!(topic.after, after, "{}", topic.name);
    }
}

#[test]
fn every_lesson_is_in_its_place_with_its_cards_and_quiz() {
    let pack = pack();
    for (topic, overview, lessons) in PLAN {
        let parts = a_topic(&pack, topic, overview);
        let there: Vec<_> = parts
            .iter()
            .map(|page| (page.slug.as_str(), page.title.as_str()))
            .collect();
        assert_eq!(there, lessons, "{topic}");
        for (order, page) in (1..).zip(parts) {
            assert_eq!(page.order, Some(order), "{}.md", page.slug);
        }
    }
}

#[test]
fn it_has_49_lessons_7_overviews_245_cards_and_49_quizzes() {
    let pack = pack();
    let overviews = pack.wiki.iter().filter(|page| page.overview.is_some());
    let overviews = overviews.count();
    let cards: usize = pack.decks.iter().map(|deck| deck.cards.len()).sum();
    assert_eq!(
        (pack.wiki.len() - overviews, overviews, cards),
        (49, 7, 245)
    );
    assert_eq!(pack.quizzes.len(), 49);
}

/// Ids are unique across packs, and the other subjects have plain ones such as
/// `foundations-caching`.
#[test]
fn the_ids_of_cards_and_quizzes_start_with_ml() {
    let pack = pack();
    let cards = pack.decks.iter().flat_map(|deck| &deck.cards);
    let ids = cards.map(|card| card.id.as_str());
    for id in ids.chain(pack.quizzes.iter().map(|file| file.slug.as_str())) {
        assert!(id.starts_with("ml-"), "{id}");
    }
}

/// A picture stands right under each `##` heading, or under the `###` heading it begins with.
#[test]
fn every_page_is_in_pictures_with_one_under_each_heading_of_a_lesson() {
    for page in &pack().wiki {
        is_in_pictures(page);
        if page.overview.is_some() {
            continue;
        }
        let blocks: Vec<&str> = page
            .body
            .split("\n\n")
            .map(str::trim)
            .filter(|block| !block.starts_with("### "))
            .collect();
        for pair in blocks.windows(2) {
            assert!(
                !pair[0].starts_with("## ") || pair[1].starts_with("!["),
                "{}.md: no picture under `{}`",
                page.slug,
                pair[0]
            );
        }
        let pictures = visual_references(&page.body).len();
        if page.topics[0] == CASE_STUDIES {
            assert_eq!(sections(page), STEPS, "{}.md", page.slug);
            let last = page.body.lines().rfind(|line| line.starts_with("### "));
            assert_eq!(last, Some("### The whole design"), "{}.md", page.slug);
            assert!((11..=13).contains(&pictures), "{}: {pictures}", page.slug);
        } else {
            assert!((5..=8).contains(&pictures), "{}: {pictures}", page.slug);
        }
    }
}
