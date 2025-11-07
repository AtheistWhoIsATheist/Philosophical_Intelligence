#!/usr/bin/env python3
"""Create comprehensive corpus source files for all authors."""
from pathlib import Path

sources = {
    "Goldman": {
        "file": "goldman_reliabilism.txt",
        "title": "Goldman - What is Justified Belief? (Excerpt)",
        "content": "Knowledge does not require justification in the traditional sense, only reliability. A belief is justified if it is produced by a reliable cognitive process. This reliabilist approach solves many of the problems facing traditional justification theories."
    },
    "Frankfurt": {
        "file": "frankfurt_compatibilism.txt",
        "title": "Frankfurt - Freedom of the Will (Excerpt)",
        "content": "Free will is compatible with determinism through conditional analysis. What matters for freedom is not whether one could have done otherwise in an absolute sense, but whether one acts in accordance with one's second-order desires. Hierarchical models of agency preserve freedom even in a deterministic universe."
    },
    "Rawls": {
        "file": "rawls_constructivism.txt",
        "title": "Rawls - Political Liberalism (Excerpt)",
        "content": "Moral facts are constructed by human social practices through the process of reflective equilibrium. Justice is not discovered in a platonic realm but constructed through a process of rational deliberation under ideal conditions."
    },
    "Dennett": {
        "file": "dennett_consciousness.txt",
        "title": "Dennett - Consciousness Explained (Excerpt)",
        "content": "Consciousness is an emergent property of complex physical systems. The 'hard problem' is a mistaken way of framing the issue. Phenomenal consciousness can be fully explained by functional and computational processes in the brain."
    },
    "Brouwer": {
        "file": "brouwer_intuitionism.txt",
        "title": "Brouwer - Intuitionism and Formalism (Excerpt)",
        "content": "Mathematical objects are mental constructions without independent existence. Mathematics is a free creation of the human mind, not a discovery of pre-existing truths. The law of excluded middle cannot be assumed for infinite domains."
    },
    "Gettier": {
        "file": "gettier_cases.txt",
        "title": "Gettier - Is Justified True Belief Knowledge? (Excerpt)",
        "content": "Gettier cases show that justified true belief is insufficient for knowledge. One can have a justified true belief that is nevertheless true only by accident. The tripartite analysis must be supplemented with additional conditions."
    },
    "Hume": {
        "file": "hume_is_ought.txt",
        "title": "Hume - A Treatise of Human Nature (Excerpt)",
        "content": "The is-ought gap prevents derivation of moral facts from natural facts. One cannot validly move from purely descriptive premises to normative conclusions. Moral distinctions are derived from sentiment, not reason."
    },
    "Levine": {
        "file": "levine_explanatory_gap.txt",
        "title": "Levine - Materialism and Qualia (Excerpt)",
        "content": "The explanatory gap between physical and phenomenal properties undermines physicalism. Even if consciousness is physically realized, we cannot explain why particular physical states give rise to particular phenomenal experiences. This gap is not merely epistemic but reveals a fundamental limit of physicalist explanation."
    },
    "Benacerraf": {
        "file": "benacerraf_dilemma.txt",
        "title": "Benacerraf - Mathematical Truth (Excerpt)",
        "content": "Benacerraf's dilemma shows platonism cannot explain mathematical knowledge. If mathematical objects are abstract and causally inert, how can we have epistemic access to them? A satisfactory philosophy of mathematics must account for both mathematical truth and mathematical knowledge."
    },
    "Aristotle": {
        "file": "aristotle_foundationalism.txt",
        "title": "Aristotle - Posterior Analytics (Excerpt)",
        "content": "The regress argument shows that knowledge requires a justification structure to avoid infinite regress. There must be basic beliefs that are self-justifying or justified non-inferentially. These foundational beliefs provide the basis for all other knowledge."
    },
    "Kane": {
        "file": "kane_libertarianism.txt",
        "title": "Kane - The Significance of Free Will (Excerpt)",
        "content": "Quantum indeterminacy at the micro level provides causal gaps for libertarian free will. Self-forming actions involve neural networks poised near unstable equilibria where quantum effects can be amplified. This provides the indeterminism needed for genuine alternative possibilities."
    },
    "Mackie": {
        "file": "mackie_error_theory.txt",
        "title": "Mackie - Ethics: Inventing Right and Wrong (Excerpt)",
        "content": "Moral disagreement across cultures would be inexplicable if moral facts were mind-independent. The best explanation of moral diversity is that there are no objective moral values. Moral language presupposes objectivity but this presupposition is systematically false."
    },
    "Quine": {
        "file": "quine_indispensability.txt",
        "title": "Quine - On What There Is (Excerpt)",
        "content": "The indispensability of mathematics to science supports realism about mathematical entities. We should be ontologically committed to whatever is indispensable to our best scientific theories. Since mathematics is indispensable, mathematical objects exist."
    }
}

corpus_dir = Path("/workspace/corpus")
corpus_dir.mkdir(exist_ok=True)

for author, data in sources.items():
    file_path = corpus_dir / data["file"]
    content = f"# {data['title']}\n\n{data['content']}"
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {data['file']}")

print(f"\nTotal: {len(sources)} source documents created")
