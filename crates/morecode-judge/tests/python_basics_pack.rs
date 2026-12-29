//! The shipped Python basics pack (`packs/python-basics-core/`): its nine topics, each one short
//! lesson and two or three easy problems. `content_packs.rs` runs its references and the examples of
//! its lessons, as it does those of every pack.

use std::path::Path;

use morecode_judge::pack::{self, Difficulty, Language, Pack, Subject};

/// The topics, in the order of the learning path, each with how many problems it has.
const TOPICS: [(&str, usize); 9] = [
    ("First steps", 2),
    ("Strings", 2),
    ("Conditions", 3),
    ("Lists", 2),
    ("Loops", 3),
    ("Functions", 2),
    ("Dictionaries and sets", 3),
    ("Useful functions", 3),
    ("Classes", 2),
];

fn load() -> Pack {
    let dir = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../packs/python-basics-core");
    pack::load(&dir).unwrap_or_else(|found| panic!("{found:#?}"))
}

#[test]
fn the_pack_teaches_python_basics_in_nine_topics() {
    let pack = load();
    assert_eq!(pack.manifest.subject, Subject::PythonBasics);
    assert_eq!(pack.manifest.subject.language(), Language::Python);
    assert_eq!(pack.roadmaps.len(), 1);
    let topics: Vec<&str> = pack.roadmaps[0]
        .roadmap
        .topics
        .iter()
        .map(|topic| topic.name.as_str())
        .collect();
    assert_eq!(topics, TOPICS.map(|(name, _)| name));
}

/// The list of problems, the path and the lessons agree: a problem is on the lesson of its one topic,
/// in the same order everywhere, and all are easy.
#[test]
fn each_topic_is_one_lesson_with_its_few_easy_problems() {
    let pack = load();
    assert_eq!(pack.wiki.len(), TOPICS.len());
    let mut in_order = Vec::new();
    for (topic, count) in TOPICS {
        let lessons: Vec<_> = pack
            .wiki
            .iter()
            .filter(|page| page.topics == [topic])
            .collect();
        assert_eq!(lessons.len(), 1, "{topic}");
        assert!(lessons[0].overview.is_some(), "{topic}");
        let problems: Vec<_> = pack
            .problems
            .iter()
            .filter(|problem| problem.meta.topics == [topic])
            .collect();
        assert_eq!(problems.len(), count, "{topic}");
        for problem in &problems {
            assert_eq!(
                problem.meta.difficulty,
                Difficulty::Easy,
                "{}",
                problem.slug
            );
            assert_eq!(problem.hints.len(), 1, "{}", problem.slug);
        }
        let slugs: Vec<&str> = problems.iter().map(|one| one.slug.as_str()).collect();
        assert_eq!(lessons[0].problems, slugs, "{topic}");
        in_order.extend(slugs);
    }
    let all: Vec<&str> = pack.problems.iter().map(|one| one.slug.as_str()).collect();
    assert_eq!(all, in_order);
    assert_eq!(pack.manifest.problems, in_order);
}
