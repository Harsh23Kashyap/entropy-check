@inductive DistTree DistLeaf() DistBranch(DistUInt32, DistTree, DistTree)

function depth(l::DistTree)
    @match(l, [
        DistLeaf() -> DistUInt32(0),
        DistBranch(x, l, r) -> begin
            dl, dr = depth(l), depth(r)
            @alea_ite if dl > dr
                DistUInt32(1) + dl
            else
                DistUInt32(1) + dr
            end
        end
    ])
end

var_vals = Valuation()
adnodes_of_interest = Dict{String, ADNode}()
function register_weight!(s)
    var = Var("$(s)_before_sigmoid")
    var_vals[var] = 0
    weight = sigmoid(var)
    adnodes_of_interest[s] = weight
    weight
end

# Return tree
function gen_bst(size, lo, hi)
    @alea_ite if size == 0 || flip(register_weight!("sz$(size)"))
        DistLeaf()
    else
        x = unif(lo, hi)
        DistBranch(x, gen_bst(size-1, lo, x), gen_bst(size-1, x, hi))
    end
end
