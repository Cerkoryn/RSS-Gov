// Japanese localisation for the RSS-Gov interactive pages.
// Loaded only by pages under /ja/ before common.js.
window.RSS_JA = (() => {
  const axes = {
    participation: {
      short: "参加率",
      family: "参加率",
      question: "委任済みADAのうち、明示的な投票（賛成・反対・棄権）に参加した割合",
      change: "ポイント差",
      unit: " pt",
      basis: "シミュレーション値（DRepの投票増加と委任者の利回り移動の仮定に依存）",
      goal: "委任済みADAのうち、明示的な投票（賛成・反対・棄権）に参加した割合はどれくらいか",
    },
    tau67: {
      short: "分散性",
      family: "分散性",
      question: "投票力の67%超を占めるのに必要な最小DRep数",
      change: "DRep数の差",
      unit: "人",
      basis: "シミュレーション値（利回り移動と広報効果の仮定に依存）",
      goal: "投票力の67%超（トレジャリー引き出しの可決基準）を占めるのに何人のDRepが必要か",
    },
    backing: {
      short: "自己プレッジ",
      family: "自己プレッジ",
      question: "DRepに委任されたADAのうち、DRep自身のプレッジで裏付けられている割合",
      change: "ポイント差",
      unit: " pt",
      basis: "オンチェーンで紐づく口座から推定した暫定値（変化はプレッジ追加の仮定に依存）",
      goal: "DRepへの委任ADAのうち、DRep自身のプレッジで裏付けられている割合はどれくらいか",
    },
    annual_cost_ada: {
      short: "トレジャリー支出",
      family: "トレジャリー支出",
      question: "配布手数料を含む年間トレジャリー支出額（ADA）",
      change: "百万ADA/年",
      unit: "M",
      basis: "配布手数料を含む年間総支給額のうち、トレジャリーが負担する額",
      goal: "配布手数料を含め、トレジャリーから年間何ADAを支出するか",
    },
    split_gain: {
      short: "シビルリスク",
      family: "シビル耐性",
      question: "テストした分裂パターンで、1グループが余分に獲得できる報酬シェアの最大値",
      change: "シェア増加（pt）",
      unit: " pt",
      basis: "現在のスナップショットで計算した、分裂による追加報酬シェアの最大値",
      goal: "分裂テストでDRepと委任者のグループが得る報酬シェアは最大何ポイント増えるか",
    },
  };

  const ideas = {
    capped: "各DRepの投票力を上限2,000万ADAまで計算",
    counted_cap: "各DRepの投票力を上限500万ADAまで計算",
    delegator_count_sqrt: "委任者数の平方根に応じて配分",
    delegator_even_yield: "委任者への利回りを全DRepで一律にする",
    delegator_sqrt_pots: "委任者枠を投票力の平方根で配分",
    delegator_yield_cap: "委任者利回りを一律利回りの2倍までに制限",
    delegators_first: "報酬の大部分を委任者へ一律利回りで配分",
    equal: "投票した全DRepに均等配分",
    equal_plus_power: "半分を均等配分、半分を投票力に比例配分",
    exclude_k_pay_n: "上位を除いた次の順位層へ1票ごとの定額報酬",
    middle_out: "上位を除き、次の100人に均等配分",
    min_delegators: "委任者10人以上のDRepのみ対象",
    min_pledge: "最低プレッジ額を満たすDRepのみ対象",
    no_vote_minimum: "最低投票率の条件なし",
    pledge_pot_grows: "半分を投票力に比例、プレッジ比例枠はプレッジ総額の年率8%まで拡大",
    base_pay_first: "上位100人へ1票ごとの基本報酬、残りを投票力とプレッジで半分ずつ配分",
    locked_pay: "上位100人へ均等配分、投票力5,000万ADA超はプレッジとしてロック",
    locked_pay_fee: "提案者手数料から上位100人へ均等配分、5,000万ADA超はロック（ハードフォーク要）",
    locked_three_pots: "上位100人へ均等・投票力・プレッジの3枠で配分、5,000万ADA超はロック",
    budget_plus_fee: "予算に提案者手数料を上乗せし、投票力とプレッジで半分ずつ配分（ハードフォーク要）",
    pledge_hard_cap: "投票力自体をプレッジの1,000倍に制限（ハードフォーク要）",
    pledge_held: "3か月保有したプレッジのみ有効",
    pledge_soft_cap: "プレッジに比例（L=1・最低投票率なし）",
    pot_grows_with_pledge: "投票したプレッジ総額に応じて報酬枠を拡大",
    power_plus_pledge: "半分を投票力に比例、半分をプレッジに比例配分",
    proportional: "投票力に比例（最低投票率なし）",
    proposer_fee: "予算ではなく提案者手数料からDRepへ配分（ハードフォーク要）",
    proposer_fee_delegators: "提案者手数料からDRepと委任者へ配分（ハードフォーク要）",
    rationale: "根拠（Rationale）付き投票を2倍に評価",
    skipped_paid_quarter: "除外対象の上位DRepにも通常の4分の1を配分",
    small_drep_floor: "一定の支持基盤があるDRepのみ対象",
    sqrt: "投票力の平方根に比例して配分",
    threshold_k: "投票力1%以上のDRepに均等配分",
    threshold_k_proportional: "投票力に比例（投票力1%以上）",
    top_100_gated: "投票率の高い上位100人のDRepに均等配分",
    top_haircut: "上位DRepの報酬を通常の4分の1に減額",
    top_m_equal: "上位100人のDRepに均等配分",
    top_m_proportional: "投票力に比例（上位100人）",
  };

  const inputs = {
    "DRep pledge accounts (signed declaration, checked on chain)": "DRepのプレッジ口座（署名付き申告をオンチェーンで確認）",
    "DRep votes per governance action": "各ガバナンスアクションに対するDRepの投票履歴",
    "DRep voting power per epoch": "エポックごとのDRep投票力",
    "per-account DRep delegation and balance per epoch": "エポックごとの各口座のDRep委任先と残高",
    "vote rationale anchors": "投票根拠（Rationale）のアンカー",
  };

  const channels = {
    voting_only: "DRepの投票増加",
    yield_only: "委任者の利回り移動",
    reinvest_only: "広報による委任獲得",
    pledge_only: "DRepのプレッジ追加",
  };

  const checks = {
    "DReps needed for over 67% of power": "投票力の67%超を占めるDRep数",
    "Effective number of DReps": "有効DRep数",
    "Delegated to DReps (B ADA)": "DRepへの委任総額（10億ADA）",
    "Always-abstain (B ADA)": "常時棄権の総額（10億ADA）",
    "DReps with voting power": "投票力を持つDRep数",
    "Delegation share moving per epoch": "1エポックあたりの委任移動率",
    "Turnout of active DRep power": "アクティブDRep投票力の投票率",
    "Supported actions ratified": "支持基準を満たした提案の可決率",
    "Ballots per action": "1提案あたりの投票件数",
  };

  const sources = {
    "How it works: the building blocks": "仕組み: ルールを構成する基本ブロック",
    "How it works: paying from a proposer fee": "仕組み: 提案者手数料を財源にする場合",
    "The benefit principle: those who use a service pay for it": "受益者負担の原則（サービス利用者が費用を負担する考え方）",
    "ExcludeKPayN paper": "ExcludeKPayN 論文",
    "IO Research: Reward Schemes for DReps in Voltaire": "IO Research: Voltaire期におけるDRep報酬設計",
    "Birmpas et al., FC 2025: Threshold(k)": "Birmpas et al., FC 2025: Threshold(k)",
    "CIP PR #1117: Compensatory Ledger Mechanism": "CIP PR #1117: 補償レジャーメカニズム",
    "Cardano forum: what Cardano can learn from DAO incentive models": "Cardanoフォーラム: DAOインセンティブモデルからの学び",
    "DAOstar: delegate incentive programs (Optimism's top 100)": "DAOstar: デリゲート報酬プログラム調査（Optimism上位100）",
    "Brünjes et al.: Reward Sharing Schemes for Stake Pools (pledge)": "Brünjes et al.: ステークプール報酬共有スキーム（プレッジ）",
    "CIP-50: Pledge Leverage-Based Staking Rewards (L)": "CIP-50: プレッジレバレッジ（L）に基づくステーキング報酬",
  };

  function stressLabel(t) {
    const map = {
      central_no_retention: "報酬で投票は増えるが、離脱（投票停止）は直接減らないと仮定",
      central_no_reach: "報酬を使った広報に委任獲得効果がないと仮定（投票活発なDRepへの選好は維持）",
      central_abstainers_stay: "常時棄権（Always-Abstain）口座は報酬があっても移動を早めないと仮定",
      central_poor: "DRepのプレッジ追加上限を「追跡できる保有残高の2倍まで」に制限",
      central_rich: "DRepのプレッジ追加上限を「保有残高（最低でも投票力の1%）の7倍まで」に拡大",
      central_whale: "年利5%以上を求める1億ADA保有の新規参入者が1人のDRepとして参入",
      central_whale_split: "年利1%以上を求める1億ADA保有の新規参入者が最大20人のDRepに分裂（終了後も1年間継続を想定）",
    };
    if (map[t.name]) return map[t.name];
    if (t.name === "central_size_pull") {
      const m = /\(exponent ([0-9.]+), not ([0-9.]+)\)/.exec(t.label);
      return m
        ? `委任者が大手DRepをより強く選ぶと仮定（サイズ指数 ${m[1]}、通常は ${m[2]}）`
        : "委任者が大手DRepをより強く選ぶと仮定";
    }
    return t.label;
  }

  const groupNames = {
    "The building blocks": "基本ブロック",
    "Who qualifies": "対象条件",
    "How the money is split": "DRep間の配分方法",
    "Pledge": "プレッジ（自己保有ADA）",
    "Delegators": "委任者への配分",
    "Paid by a proposer fee": "提案者手数料を財源にする",
  };

  const fields = {
    alpha: {
      short: "投票力への比例度",
      label: "投票力に応じた報酬の増え方（α）",
      help: "0は全対象DRepに均等配分、1は投票力に完全比例、0.5は平方根（その中間）です。1を超えると大手DRepほど有利になります。",
    },
    pledge_leverage: {
      short: "プレッジ上限倍率 L",
      label: "プレッジレバレッジ L: 投票力をプレッジのL倍まで計算（0で無効）",
      help: "プレッジによるソフトキャップです。ステークプールのCIP-50と同じく1〜10,000の範囲で設定します。L = 2なら、自己プレッジ1,000 ADAのDRepは最大2,000 ADA分の投票力までしか報酬計算に算入されません。DRepによる口座申告が必要です。",
    },
    activity_gate: {
      short: "最低投票率",
      label: "直近の最低投票率",
      help: "直近12エポックに終了したガバナンスアクションのうち、この割合以上に投票したDRepのみ対象にします。報酬は常に投票率に比例して増えますが、ここに下限を設けます。",
    },
    k_exclude: {
      short: "上位の除外人数",
      label: "報酬対象から外す上位DRep数",
      help: "投票力の大きい順に、ここで指定した人数分のDRepを報酬対象から外します。",
    },
    n_pay: {
      short: "対象の上限人数",
      label: "その次に報酬を受け取る最大DRep数（0で無制限）",
      help: "上位を除外したあと、投票力の大きい順にこの人数までの適格DRepにのみ報酬を配分します。",
    },
    delegator_share: {
      short: "委任者への配分比率",
      label: "委任者に配分する予算の割合",
      help: "投票した対象DRepに委任しているADA保有者にのみ配分されます。常時棄権や未投票のDRepへの委任には支払われません。",
    },
    delegator_mode: {
      short: "委任者への配分方式",
      label: "委任者枠の配分方式",
      help: "同じDRepの委任者同士は常に委任ADA量に比例して受け取ります。ここではDRepごとの委任者枠の分け方を選びます。「DRep報酬に連動」はDRepルールに合わせ、「一律利回り」は対象DRep間で同じ利回りにし、「DRepごとの枠」は下の指数に従って計算投票力から決めます。",
      choices: {
        passthrough: "DRep報酬に連動",
        flat: "全対象DRepで一律利回り",
        per_drep: "DRepごとの枠（計算投票力から決定）",
      },
    },
    delegator_k_exclude: {
      short: "委任者除外の上位人数",
      label: "委任者への報酬を対象外にする上位DRep数",
      help: "投票力上位のこの人数分のDRepに委任している保有者には委任者報酬を配分せず、その分を他の委任者へ回します（DRep本人への報酬は別設定です）。大手からの分散を促す仕組みです。",
    },
    min_power_ada: {
      short: "最低投票力",
      label: "最低投票力（ADA）",
      help: "委任された投票力がこの額を下回るDRepは報酬対象外になります。",
    },
    min_share: {
      short: "最低投票力シェア",
      label: "全DRep投票力に対する最低シェア",
      help: "全DRep投票力のうち、この割合に満たないDRepは対象外になります。1%はThreshold(k)（k=100）に相当し、新規DRepが対象に入るには一定の委任を集める必要があります。",
    },
    min_delegators: {
      short: "最低委任者数",
      label: "最低委任者数",
      help: "100 ADA以上を保有する委任口座の最低数です。ダミーDRepを量産するコストを引き上げます。",
    },
    skip_share: {
      short: "上位の除外シェア",
      label: "上位DRepを投票力シェアで除外（人数指定と併用不可）",
      help: "人数ではなく、上位から合計して全DRep投票力のこの割合に収まるDRepを除外します。毎ラウンド再計算されるため、分散が進むほど除外対象が増えます。",
    },
    min_paid: {
      short: "最低対象人数",
      label: "上位除外時の最低支給DRep数（0は除外人数と同数）",
      help: "上位を除外する設計では、条件を満たす範囲で少なくとも除外人数と同じ数のDRepに支給します。この項目でその下限をさらに引き上げられます。",
    },
    roll_down: {
      short: "繰り下げ支給",
      label: "上位DRepが未投票のとき枠を下位へ繰り下げる",
      help: "上位のDRepが投票しなかった場合、その枠をすぐ下の順位のDRepへ繰り下げます。対象人数上限の設定が必要です。",
    },
    top_weight: {
      short: "除外上位への減額率",
      label: "除外対象の上位DRepに残す報酬率",
      help: "0%なら上位DRepを完全に除外します。25%なら、本来の計算額の4分の1だけ支給します。",
    },
    basis: {
      short: "規模の基準",
      label: "DRepの規模を何で測るか",
      help: "投票力ではなく委任者数を使うと小口保有者の多いDRepに有利になりますが、口座は安価に作れるためダミー委任者を増やす抜け道も生まれます。",
      choices: {
        power: "投票力（ADA）",
        delegators: "委任者数",
      },
    },
    equal_share: {
      short: "均等配分の割合",
      label: "DRep枠のうち均等配分する割合",
      help: "この割合は規模にかかわらず投票率のみで分け、残りを上のルールで配分します。50%と投票力比例の組み合わせはハイブリッド型になります。1票定額報酬とは併用できません。",
    },
    power_share: {
      short: "投票力比例の割合",
      label: "DRep枠のうち、プレッジ上限を適用せず投票力で配分する割合",
      help: "この部分はプレッジのソフトキャップを適用せず、残りには適用します。プレッジレバレッジと投票力の指数はともに0より大きく、ハードキャップは無効にします。均等配分の割合との合計は100%未満にしてください。全額を委任者に支払う場合は「DRep報酬に連動」を選びます。",
    },
    per_vote_ada: {
      short: "1票あたり定額",
      label: "1票あたりの固定報酬（0で予算全額を配分）",
      help: "規模にかかわらず1票ごとに定額を支払い、予算は上限として機能します（余った分は支出されません）。上限を超える場合は全員一律に縮小されます。比例度0・委任者配分0・均等枠0・根拠ボーナス0が必要です。",
    },
    base_per_vote_ada: {
      short: "1票あたり基本報酬",
      label: "残りの配分前に支給する1票あたりの基本報酬（0でなし）",
      help: "対象DRepは規模にかかわらず、除外対象の上位DRepも含め、まず1票ごとにこの額を受け取ります。残りを上のルールで配分し、委任者への配分も残りからのみ行います。1票定額報酬・根拠公開ボーナスとは併用できません。",
    },
    base_n_pay: {
      short: "基本報酬の対象人数",
      label: "基本報酬を支給する投票力上位の人数（0で対象DRep全員）",
      help: "条件を満たすDRepのうち投票力の大きい順に、除外対象の上位DRepも含めて数えます。基本報酬がなければ影響しません。",
    },
    base_max_share: {
      short: "基本報酬の上限割合",
      label: "財源のうち基本報酬に使う最大割合",
      help: "票数に応じた額がこの割合を超える場合は、基本報酬を全員一律に縮小します。基本報酬がなければ影響しません。",
    },
    max_award_share: {
      short: "1人あたり上限シェア",
      label: "1人のDRepが受け取れる最大シェア（0で上限なし）",
      help: "DRep枠のうち1人が受け取れる割合の上限です。既定では上限超過分は未支出として残しますが、下の再配分を有効にすると他の対象DRepへ回せます。",
    },
    redistribute_cap: {
      short: "上限超過分の再配分",
      label: "1人あたり上限を超えた分を他の対象DRepへ配分する",
      help: "無効の場合は上限超過分が未支出のまま残ります。有効にすると、上限に達していない他の対象DRepへ元の配分比に応じて再配分し、対象DRepが十分いれば枠を全額支給します。1人あたり上限シェアが0より大きく、1票定額報酬が無効のときのみ使えます。",
    },
    cap_ada: {
      short: "計算投票力の上限",
      label: "報酬計算に含める投票力の上限（空欄で上限なし）",
      help: "この額を超える投票力は報酬計算に算入しません。実際の投票力自体は変わりません。",
    },
    rationale_bonus: {
      short: "根拠公開ボーナス",
      label: "根拠（Rationale）を公開した投票への加算率",
      help: "100%にすると、根拠を公開した投票の重みが2倍になります。チェーン上で確認できるのは根拠の存在のみで、内容の質までは判定できません。1票定額報酬とは併用できません。",
    },
    min_pledge_ada: {
      short: "最低プレッジ額",
      label: "対象になるための最低プレッジ額（ADA）",
      help: "プレッジがこの額未満のDRepとその委任者は対象外になります。ダミーDRepを作るたびにこの額の自己ADAが必要になります。口座申告が必要です。R23.1ではソフトキャップを併用すると、最低額未満のDRepでも1エポック分の追加で最低額に達することがあります。プレッジレバレッジが0なら追加しません。",
    },
    pledge_rate: {
      short: "プレッジ連動の報酬枠",
      label: "投票したプレッジ総額に対する年率上限（0で無効）",
      help: "各ラウンドの報酬総額を、投票した対象DRepのプレッジ合計に対する年率上限までに抑えます。予算は上限となり、余剰は支出されません。口座申告が必要です。",
    },
    pledge_pot_rate: {
      short: "プレッジ枠のみ連動",
      label: "プレッジ比例枠だけをプレッジ総額の年率上限までに抑える（0で無効）",
      help: "上の設定を財源の一部だけに適用します。均等枠と投票力比例枠は全額支給し、残りのプレッジ比例枠はプレッジの増加に応じて拡大します。支給しない分は支出されません。均等枠または投票力比例枠と、0より大きいプレッジレバレッジが必要です。ハードキャップと上の設定は無効にします。",
    },
    pledge_hold_epochs: {
      short: "プレッジ保有期間",
      label: "プレッジが有効になるまでの連続保有エポック数（0で次エポックから）",
      help: "直近のこのエポック数の境界すべてで保有していた最小プレッジ額のみを算入します。追加分は待機が必要で、引き出した分は即座に除外されます。",
    },
    lock_above_ada: {
      short: "報酬ロックの基準",
      label: "この投票力を超えるDRepの報酬をロックする（0で無効）",
      help: "対象のDRepにも全額を支給しますが、プログラム終了まで本人のプレッジとしてロックされるため、委任を集める費用には使いにくくなります。スコアは、ロックした報酬の4分の1が委任獲得に使われる前提です。完全に機能する場合と効かない場合の結果も詳細に示します。口座申告は不要です。",
    },
    hard_cap: {
      short: "プレッジハードキャップ",
      label: "投票力自体にもプレッジ上限を適用（ハードフォーク要）",
      help: "報酬計算だけでなく実際の投票力自体をプレッジのL倍までに制限します。可決ルールが変わるため、ハードフォークと憲法改正が必要です。",
    },
    delegator_alpha: {
      short: "委任者枠の比例度",
      label: "「DRepごとの枠」での計算投票力への比例度",
      help: "1は計算投票力に比例、0は全対象DRepに同じ委任者枠（小規模DRepほど高利回り）、0.5はその中間です。「DRepごとの枠」を選んだときのみ有効です。",
    },
    delegator_yield_cap: {
      short: "委任者利回りの上限倍率",
      label: "一律利回りに対する委任者利回りの上限倍率（0で無効）",
      help: "どのDRepの委任者利回りも、一律利回りのこの倍率を超えないように制限し、超過分を他の委任者へ回します。小規模DRepの極端な高利回りを防ぎます。",
    },
    fee_ada: {
      short: "提案者手数料財源",
      label: "予算ではなく提案者手数料から支給（ハードフォーク要）",
      help: "終了した各ガバナンスアクションのデポジットから一部を手数料として徴収し、報酬財源にします。現在は全額返還されるためハードフォークが必要です。手数料が高いほど提案数が減る前提で、複数の標準手数料水準で自動評価されます。",
    },
    fee_tops_up: {
      short: "予算への手数料上乗せ",
      label: "予算と提案者手数料の両方から支給",
      help: "他のルールと同じ各予算に、1件あたり1万ADAの提案者手数料を上乗せして評価します。トレジャリー支出に計上するのは予算の負担分のみです。",
    },
  };

  function jaAda(x) {
    if (x >= 1e8) return Number((x / 1e8).toPrecision(5)) + "億ADA";
    if (x >= 1e4) return Number((x / 1e4).toPrecision(5)) + "万ADA";
    return Math.round(x).toLocaleString("ja-JP") + " ADA";
  }
  const g6 = (x) => String(+Number(x).toPrecision(6));
  const wPct = (x) => g6(Math.round(x * 10000) / 100) + "%";
  const capped = (v) => v !== null && v !== undefined && Number.isFinite(v);

  function jaSize(s, pledge = true) {
    let what = s.basis === "delegators" ? "委任者数" : "投票力";
    if (s.basis === "power") {
      const limits = [];
      if (s.pledge_leverage && pledge) limits.push(s.pledge_leverage === 1 ? "自己プレッジと同額まで" : `自己プレッジの${g6(s.pledge_leverage)}倍まで`);
      if (capped(s.cap_ada)) limits.push(`${jaAda(s.cap_ada)}まで`);
      if (limits.length) what += `（${limits.join("、かつ")}を上限に計算）`;
    }
    return what;
  }

  function jaBy(alpha, size) {
    if (alpha === 0) return "均等に";
    if (alpha === 1) return `${size}に比例して`;
    if (alpha === 0.5) return `${size}の平方根に比例して`;
    return `${size}の${g6(alpha)}乗に比例して`;
  }

  function sentence(s, period = "年間") {
    if (!(s.budget_ada > 0 || s.fee_ada > 0)) return "報酬は支払いません。";
    const pLabel = period === "a year" ? "年間" : period;
    const money = s.budget_ada ? [`${pLabel}${jaAda(s.budget_ada)}`] : [];
    if (s.fee_ada) money.push(`終了するガバナンスアクション1件あたり${jaAda(s.fee_ada)}の提案者手数料`);
    const out = [`財源は${money.join("と")}です。`];
    const votes = s.activity_gate ? `直近の提案の${wPct(s.activity_gate)}以上に投票し` : "投票し";
    const needs = [];
    if (s.min_power_ada) needs.push(`投票力${jaAda(s.min_power_ada)}以上`);
    if (s.min_share) needs.push(`全DRep投票力の${wPct(s.min_share)}以上`);
    if (s.min_delegators) needs.push(`委任者${s.min_delegators}人以上`);
    if (s.min_pledge_ada) needs.push(`プレッジ${jaAda(s.min_pledge_ada)}以上`);
    out.push(needs.length ? `${votes}、${needs.join("かつ")}を満たすDRepが対象です。` : `${votes}たDRepが対象です。`);
    if (s.base_per_vote_ada) {
      const who = s.base_n_pay ? `そのうち投票力上位${s.base_n_pay}人` : "その全員";
      const most = s.base_max_share < 1 ? `（財源の${wPct(s.base_max_share)}まで）` : "";
      out.push(`まず${who}に1票あたり${jaAda(s.base_per_vote_ada)}の基本報酬を支給します${most}。残りは次のように配分します。`);
    }

    const ranks = [];
    if (s.skip_share) ranks.push(`合計で投票力の${wPct(s.skip_share)}までに収まる上位DRep`);
    else if (s.k_exclude) ranks.push(`投票力上位${s.k_exclude}人のDRep`);
    if (ranks.length) {
      ranks[0] += s.top_weight ? `には通常の${wPct(s.top_weight)}を支給します` : "は対象外です";
      if (s.min_paid > s.k_exclude) ranks[0] += `（ただし最低${s.min_paid}人は支給対象とします）`;
    }
    if (s.n_pay) {
      let line = ranks.length ? `残りのうち上位${s.n_pay}人のみに支給します` : `適格な上位${s.n_pay}人のみに支給します`;
      if (s.roll_down) line += "（上位が未投票の場合は枠を下位へ繰り下げます）";
      ranks.push(line);
    }
    if (ranks.length) out.push(ranks.join("。") + "。");

    const reps = s.delegator_share ? `報酬の${wPct(1 - s.delegator_share)}をDRepへ` : "報酬の全額をDRepへ";
    let how = jaBy(s.alpha, jaSize(s)) + "配分します";
    const pots = s.equal_share ? [`${wPct(s.equal_share)}を均等に`] : [];
    if (s.power_share) pots.push(`${wPct(s.power_share)}を${jaBy(s.alpha, jaSize(s, false))}`);
    if (pots.length) how = `${pots.join("、")}、残りを${jaBy(s.alpha, jaSize(s))}配分します`;
    const extras = [];
    if (s.rationale_bonus) extras.push(`根拠公開付きの投票は${g6(1 + s.rationale_bonus)}倍に評価`);
    if (s.per_vote_ada) extras.push(`1票あたり上限${jaAda(s.per_vote_ada)}`);
    if (s.max_award_share) extras.push(`1人あたり上限はDRep枠の${wPct(s.max_award_share)}${s.redistribute_cap ? "（超過分は他の対象DRepへ再配分）" : ""}`);
    out.push(`${reps}${how}${extras.length ? `（${extras.join("、")}）` : ""}。`);

    if (s.delegator_share) {
      let dHow;
      if (s.delegator_mode === "flat") dHow = "対象DRep全体で一律の利回りとなるよう";
      else if (s.delegator_mode === "passthrough") dHow = "各対象DRepの報酬額に比例させて";
      else if (s.delegator_alpha === s.alpha && s.basis === "power" && !s.equal_share && !s.power_share) dHow = "DRep枠と同じ方式で";
      else dHow = jaBy(s.delegator_alpha, jaSize({ ...s, basis: "power" }));
      let line = `残りの${wPct(s.delegator_share)}は対象DRepの委任者へ${dHow}配分します`;
      if (s.delegator_k_exclude) line += `（ただし上位${s.delegator_k_exclude}人のDRepの委任者は対象外）`;
      if (s.delegator_yield_cap && s.delegator_mode !== "flat") line += `（各DRepの委任者利回りは一律利回りの${g6(s.delegator_yield_cap)}倍を上限）`;
      out.push(line + "。");
    }
    if (s.pledge_rate) out.push(`各ラウンドの支給額は、投票したプレッジ総額の年率${wPct(s.pledge_rate)}相当を上限とし、余剰は支出されません。`);
    if (s.pledge_pot_rate) out.push(`プレッジで配分する枠の支給額は、投票したプレッジ総額の年率${wPct(s.pledge_pot_rate)}相当を上限とし、余剰は支出されません。`);
    const readsPledge = s.pledge_leverage > 0 || s.min_pledge_ada > 0 || s.pledge_rate > 0;
    if (readsPledge && s.pledge_hold_epochs) out.push(`プレッジは${s.pledge_hold_epochs}エポック連続で保有した分のみ有効です。`);
    if (s.lock_above_ada) out.push(`投票力が${jaAda(s.lock_above_ada)}を超えるDRepの報酬は、プログラム終了まで本人のプレッジとしてロックされます。`);
    if (s.hard_cap) out.push(`投票力自体も自己プレッジの${g6(s.pledge_leverage)}倍を上限とします。`);
    return out.join("");
  }

  function notes(s) {
    if (!(s.budget_ada > 0 || s.fee_ada > 0)) return [];
    const out = [];
    if (s.rationale_bonus > 0) out.push("アンカーで確認できるのは根拠の存在だけであり、内容の質は保証されません。");
    if (s.basis === "delegators") out.push("口座は安価に作成できるため、委任者数に応じた報酬はダミー口座を誘発しやすくなります。");
    if (s.delegator_share > 0) out.push("少額であっても全委任口座へCIP-159の直接入金で支払う前提です。");
    const readsPledge = s.pledge_leverage > 0 || s.min_pledge_ada > 0 || s.pledge_rate > 0;
    if (readsPledge) out.push("プレッジはレジャー上の概念ではないため、DRepによる口座申告が必要です。");
    if (readsPledge && s.pledge_hold_epochs > 0) out.push("一定期間の保有条件は、申告口座の各エポック境界における残高と委任先から確認します。");
    if (s.lock_above_ada > 0) out.push("ロックされる報酬は、DRep本人のステークキーを持つ時限スクリプトアドレスに支払います。DRepが手元の別のADAを代わりに使うことは防げません。");
    if (s.hard_cap) out.push("投票力の上限設定は可決ルールを変更するため、ハードフォークと憲法改正が必要です。");
    if (s.fee_ada > 0) out.push("現在は提案デポジットが全額返還されるため、手数料の徴収にはハードフォークが必要です。");
    return out;
  }

  function fixedPayError(s) {
    if (!s.per_vote_ada) return null;
    if (s.alpha !== 0 || s.delegator_share) return "1票あたり定額報酬は全DRep一律のため、投票力への比例度（α）と委任者への配分比率を0にしてください。";
    if (s.equal_share) return "1票あたり定額報酬では、均等配分枠を0にしてください。";
    if (s.rationale_bonus) return "1票あたり定額報酬では、根拠公開ボーナスを0にしてください。";
    if (s.redistribute_cap) return "1票あたり定額報酬では、上限超過分の再配分を無効にしてください。";
    return null;
  }

  function glossary(m, adaFn, numFn, monthsFn, forgone) {
    return [
      ["無報酬ガバナンス", `過去の投票と委任の履歴に合わせて構築した、報酬なしの${monthsFn(m.epochs)}か月間ベースラインです。`],
      ["設計（デザイン）", `1つの報酬ルールに、年間予算（${m.budgets.map((x) => adaFn(x)).join("・")} ADA）または提案者手数料（1件あたり${m.fees.map((x) => numFn(x, 0)).join("・")} ADA）を組み合わせたものです。各予算に${numFn(m.top_up_fee, 0)} ADAの手数料を上乗せするルールもあります。`],
      ["グリッド・アイデア・コミュニティ提案", "グリッドは基本ブロックの全組み合わせ、アイデアは既存研究や検証済みの着想、コミュニティ提案は外部からの提出ルールです。すべて同じ条件でシミュレーションします。"],
      ["純便益（Net benefit）", `参加率・分散性・自己プレッジの改善効果をADA換算し、トレジャリー支出、シビル分裂ペナルティ、提案者手数料で抑止が見込まれる提案1件につき${numFn(forgone, 0)} ADAを差し引いた指標です。重みスライダーで自分の重視度に合わせて並べ替えられます。`],
      ["トレジャリー支出", "報酬と配布手数料のうち、トレジャリーから支払う1 ADAを1 ADAとして計上します。提案者手数料による直接支出は0 ADAです。シビルペナルティは財源を問わず、配布手数料を含む総支給額から計算します。"],
      ["想定する反応の強さ", "「弱・中・強」は、報酬に対してDRepや委任者がどれほど行動を変えるかの仮定です。メインネットでの報酬実績がないため、実際の反応は未知です。"],
      ["ストレステスト", "「常時棄権の口座が利回りに反応しない場合」など、仮定を1つだけ変えて結果の頑健さを確かめる検証です。"],
      ["シビルリスク", `2つのスナップショット試験のうち大きい方の追加報酬シェアです。(1)現在最大の委任口座と同額（${adaFn(m.outsider)} ADA）を持つ外部者が複数DRepに分裂した場合、(2)既存DRepが委任者と共に2〜20体に分裂した場合を比較します。`],
      ["± と95%区間", `同じ仮定のもとでの乱数によるぶれ（シミュレーション誤差）を示す95%区間です（各設計の実行回数: 弱${numFn(m.scenario_seeds.low, 0)}回・中${numFn(m.scenario_seeds.central, 0)}回・強${numFn(m.scenario_seeds.high, 0)}回）。順位は「中」で決まります。`],
      ["スナップショット計算とシミュレーション", "シビル分裂リスクは今日のチェーン状態に対する厳密な計算値です。年間支出とガバナンス指標の変化はシミュレーション結果です。"],
      ["プレッジ（自己保有ADA）", "DRep自身が保有し、自分に委任しているADAです。登録手数料の支払元やメタデータの受取アドレスから推定しているため、追跡できない保有分は漏れます。本番のパイロットでは署名付き口座申告が必要です。"],
      ["プレッジレバレッジ L", `報酬計算に含める投票力を「プレッジのL倍」までに制限する倍率です（ステークプールのCIP-50と同じ概念）。グリッドでは L = ${m.L.join(" と ")}、アイデアでは L = ${m.L[0]} を試し、提案では自由に設定できます。Lが大きいほど委任ADAの重みが増し、プレッジの影響は小さくなります。`],
      ["ハードフォーク", "投票力自体の上限設定や提案者デポジットの一部徴収はCardanoのレジャールール変更を伴うため、CIP-159とは別のハードフォークが必要です。"],
    ];
  }

  const agentTasks = {
    agent: "目的: 大きな副作用を隠さずに純便益を高めるか、2軸のパレートフロンティアを広げる新しい報酬ルールを提案してください。まず results/report.md、config.yaml、results/proposals/ を確認し、既出のルールと重複しないようにしてください。評価ロジック（model.py や ranking.py 等）は変更せず、同一シードで全既存設計および無報酬ガバナンスと比較してください。5つの指標すべて、ペア差分の95%区間、単一反応ごとの感度、トレードオフを報告し、固定シードのノイズへの過剰適合を避けてください。既存設定で表せるならGitHub提出用のYAMLを作成し、新しい基本ブロックが必要なら program.md に沿ってプルリクエストを用意してください。複数設計にまたがる明確な傾向が見つかった場合のみ LESSONS.md を更新し、モデルの不備を見つけた場合は手法レビューとして切り出してください。",
    lessons: "目的: 新しい報酬ルールを提出せずに、LESSONS.md に記載された現行の知見（レッスン）を検証し、反証を試みてください。対象レッスンのID・主張・適用範囲を明記し、調査前に「何が観測されれば反証となるか」を定義してください。評価ロジックを変えずに元の比較を再現し、ペア差分の95%区間と有意差の基準（または厳密なスナップショット計算）を確認したうえで、他の予算や反応シナリオに例外がないか探ってください。裏付けのある主張は維持し、広すぎる主張は範囲を限定し、反証されたレッスンは削除してください（廃止IDの再利用や LESSONS-HISTORY.md の編集は禁止）。5指標すべてと再現コマンドを添えてプルリクエストを作成してください。",
    method: "目的: シミュレーションモデル、行動の仮定、キャリブレーション、静的チェックに欠陥や見落としがないか監査してください。METHODS.md（または METHODS.ja.md）と model.py、calibrate.py、static.py、ranking.py、config.yaml を照らし合わせ、問題のある主張や仮定を特定してください。具体的な反例または検証手順を示し、どのステークホルダーと指標がどちらの方向に変わるかを述べたうえで、自分の仮説を反証できるチェック方法を提案してください。特定の設計を有利にするための評価変更は行わず、手法レビューのIssueを作成してください。",
  };

  return {
    axes,
    ideas,
    inputs,
    channels,
    checks,
    sources,
    stressLabel,
    groupNames,
    fields,
    sentence,
    notes,
    fixedPayError,
    glossary,
    agentTasks,
  };
})();
