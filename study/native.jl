using Alea
const ROOT=normpath(joinpath(@__DIR__,".."))
module OriginalEstimator
using Alea
const Dice=Alea
abstract type LossMgr end
mutable struct RunState
    var_vals::Valuation
    replay
end
struct Parameters
    resampling_frequency::Int
    samples_per_batch::Int
end
struct Generation
    value
    prog
end
mutable struct SpecEntropyLossMgr <: LossMgr
    p
    generation
    consider
    num_meeting
    current_loss
    current_actual_loss
    current_samples
end
SpecEntropyLossMgr(p,g,c)=SpecEntropyLossMgr(p,g,c,[],nothing,nothing,nothing)
sample_from_lang(rs::RunState,_)=()->rs.replay
to_dist(x)=x
include(joinpath(@__DIR__,"..","vendor","spec_entropy_method.jl"))
end
include(joinpath(ROOT,"vendor","tree_demo_components.jl"))
logit(x)=log(x/(1-x))
function model(name,ps)
    if name=="coin"
        vars=[Var("coin")];vals=Valuation(vars[1]=>logit(ps[1]));g=flip(sigmoid(vars[1]));return g,vars,vals,[false,true],identity
    elseif name=="bits"
        vars=[Var("bit$(i)") for i in 1:2];vals=Valuation(v=>logit(p) for (v,p) in zip(vars,ps));g=DistUInt{2}([flip(sigmoid(v)) for v in vars]);return g,vars,vals,collect(0:3),x->DistUInt{2}(x)
    elseif name=="tree-depth"
        empty!(var_vals);empty!(adnodes_of_interest);g=depth(gen_bst(3,DistUInt32(1),DistUInt32(6)));vars=[Var("sz$(i)_before_sigmoid") for i in 1:3];@assert length(var_vals)==3
        for (v,p) in zip(vars,ps);var_vals[v]=logit(p);end
        return g,vars,copy(var_vals),collect(0:3),x->DistUInt32(x)
    end
    error("Unknown model")
end
valid(name,x)=name=="coin" ? x==true : name=="bits" ? count_ones(UInt(x))==1 : x>=2
function logprob_and_score(vals,vars,query)
    expander=Alea.LogPrExpander(WMC(BDDCompiler([query])));root=Alea.expand_logprs(expander,LogPr(query));computed,grad=differentiate(vals,Derivs(root=>1.0));computed[root],[get(grad,v,0.0) for v in vars]
end
function evaluate_setting(id,name,partial,ps)
    g,vars,vals,values,constant=model(name,ps);outcomes=[];expected=zeros(length(vars));mass_gradient=zeros(length(vars));mass=0.0
    for value in values
        query=prob_equals(g,constant(value));lp,score=logprob_and_score(vals,vars,query);p=exp(lp);accepted=!partial||valid(name,value)
        rs=OriginalEstimator.RunState(vals,constant(value));mgr=OriginalEstimator.SpecEntropyLossMgr(OriginalEstimator.Parameters(1,1),OriginalEstimator.Generation(g,nothing),_->accepted)
        loss=OriginalEstimator.produce_loss(rs,mgr,1);computed,grad=differentiate(vals,Derivs(loss=>1.0));source_gradient=[get(grad,v,0.0) for v in vars];expected.+=p.*source_gradient
        if accepted;mass+=p;mass_gradient.+=p.*score;end
        push!(outcomes,Dict("value"=>value,"probability"=>p,"valid"=>accepted,"log_probability"=>lp,"score_gradient"=>score,"source_loss_gradient"=>source_gradient))
    end
    Dict("id"=>id,"model"=>name,"partial"=>partial,"probabilities"=>ps,"outcomes"=>outcomes,"valid_mass"=>mass,"valid_mass_gradient"=>mass_gradient,"source_expected_loss_gradient"=>expected,"corrected_expected_loss_gradient"=>expected+mass_gradient)
end
function json(x)
    if x===nothing;return "null"
    elseif x isa Bool;return x ? "true" : "false"
    elseif x isa Real;@assert isfinite(x);return string(x)
    elseif x isa AbstractString;return "\""*replace(x,"\\"=>"\\\\","\""=>"\\\"","\n"=>"\\n")*"\""
    elseif x isa AbstractDict;return "{"*join([json(string(k))*":"*json(x[k]) for k in sort(collect(keys(x));by=string)],",")*"}"
    elseif x isa AbstractVector || x isa Tuple;return "["*join(json.(x),",")*"]"
    end
    error("No JSON encoding for $(typeof(x))")
end
if abspath(PROGRAM_FILE)==@__FILE__
    output=length(ARGS)>0 ? ARGS[1] : joinpath(ROOT,"results","first-native.json");@assert !ispath(output)
    journal=output*".jsonl";@assert !ispath(journal)
    rows=[]
    for line in readlines(joinpath(ROOT,"data","settings.tsv"))
        id,name,p,weights=split(line,'\t');result=evaluate_setting(id,name,p=="1",parse.(Float64,split(weights,',')));push!(rows,result);open(journal,"a") do io;write(io,json(result)*"\n");end;println(id," complete");flush(stdout)
    end
    open(output,"w") do io;write(io,json(Dict("julia_version"=>string(VERSION),"rows"=>rows,"adapter"=>"Unmodified estimator arithmetic; deterministic one-outcome sampler replay, exact probability weighting"))*"\n");end
end
