subcov <- function(r, keep_names) { nm <- colnames(r$S); i <- match(keep_names, nm)
  idx <- which(lower.tri(r$S, diag=TRUE), arr.ind=TRUE); idx <- idx[order(idx[,2], idx[,1]),]
  # keep vech positions where both indices in i, ordered by new column-major order
  ni <- seq_along(i); pairs <- which(lower.tri(matrix(0,length(i),length(i)), diag=TRUE), arr.ind=TRUE); pairs <- pairs[order(pairs[,2], pairs[,1]),,drop=FALSE]
  pos <- apply(pairs, 1, function(p) { a <- max(i[p[1]], i[p[2]]); b <- min(i[p[1]], i[p[2]]); which(idx[,1]==a & idx[,2]==b) })
  S <- r$S[i,i]; colnames(S) <- keep_names; rownames(S) <- keep_names
  list(V=r$V[pos,pos], S=S, I=r$I[i,i], N=r$N[pos], m=r$m) }
