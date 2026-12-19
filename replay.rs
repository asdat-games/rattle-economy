// Demonstration host. State exists only for this process.
#[path = "build/economy.rs"]
mod economy;

fn main() -> Result<(), String> {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let usage = "usage: replay economy ORE1 BLADES1 COINS1 ORE2 BLADES2 COINS2";
    if args.len() != 7 || args[0] != "economy" {
        return Err(usage.into());
    }
    let mut state = [0u64; 7];
    for (x, v) in state.iter_mut().zip(args.iter().skip(1)) {
        *x = v.parse().map_err(|_| usage)?;
    }
    for (n, line) in std::io::stdin().lines().enumerate() {
        let line = line.map_err(|e| e.to_string())?;
        let words: Vec<_> = line.split_whitespace().collect();
        let err = format!("invalid command on line {}", n + 1);
        let [id, op, r, a] = words.as_slice() else {
            return Err(err);
        };
        let kind = match *op {
            "craft" => 1,
            "dismantle" => 2,
            "sell" => 3,
            _ => return Err(err),
        };
        let parse = |x: &str| x.parse::<u64>().map_err(|_| err.clone());
        let (id, r, a) = (parse(id)?, parse(r)?, parse(a)?);
        let [b, m, p, g, f, l, t] = state;
        let (o, s, c, u, v, w, last, ok) = economy::step(b, m, p, g, f, l, t, id, kind, r, a);
        state = [o, s, c, u, v, w, last];
        let status = if ok == 1 { "accepted" } else { "rejected" };
        println!("{id} {status} {:?}", state);
    }
    Ok(())
}
