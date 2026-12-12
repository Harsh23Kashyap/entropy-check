function produce_loss(rs::RunState, m::SpecEntropyLossMgr, epoch::Integer)
    if (epoch - 1) % m.p.resampling_frequency == 0
        sampler = sample_from_lang(rs, m.generation.prog)
        a = ADComputer(rs.var_vals)
        samples = [to_dist(sampler()) for _ in 1:m.p.samples_per_batch]
        # samples = with_concrete_ad_flips(rs.var_vals, m.generation.value) do
            # [sample_as_dist(rs.rng, a, m.generation.value) for _ in 1:m.p.samples_per_batch]
        # end

        l = Dice.LogPrExpander(WMC(BDDCompiler([
            prob_equals(m.generation.value,sample)
            for sample in samples
        ])))

        num_meeting = 0
        loss, actual_loss = sum(
            if m.consider(sample)
                num_meeting += 1
                lpr_eq = LogPr(prob_equals(m.generation.value, sample))
                lpr_eq = Dice.expand_logprs(l, lpr_eq)
                [lpr_eq * compute(a, lpr_eq), lpr_eq]
            else
                [Dice.Constant(0), Dice.Constant(0)]
            end
            for sample in samples
        )
        push!(m.num_meeting, num_meeting / length(samples))

        loss = Dice.expand_logprs(l, loss) / length(samples)
        actual_loss = Dice.expand_logprs(l, actual_loss) / length(samples)
        m.current_loss = loss
        m.current_actual_loss = actual_loss
        m.current_samples = samples
    end

    @assert !isnothing(m.current_loss)
    m.current_loss
end
