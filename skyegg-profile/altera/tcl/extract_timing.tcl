package require ::quartus::project
package require ::quartus::sta

set project_name [lindex $argv 0]
set metrics_out  [lindex $argv 1]
set out_port     [lindex $argv 2]
set in_ports_csv [lindex $argv 3]
set decimals     [expr {[llength $argv] >= 5 ? [lindex $argv 4] : 2}]
set npaths       100

proc get_port_col {pname} {
    set col [get_ports -nowarn "${pname}\[*]"]
    if {[get_collection_size $col] == 0} {
        set col [get_ports -nowarn $pname]
    }
    return $col
}

proc max_data_delay {paths} {
    set value ""
    foreach_in_collection path $paths {
        set delay [get_path_info $path -data_delay]
        if {$value eq "" || $delay > $value} {
            set value $delay
        }
    }
    return $value
}

proc fmt_delay {value decimals} {
    if {$value eq ""} { return "" }
    return [format "%.${decimals}f" $value]
}

proc restricted_clock_period {} {
    foreach domain [get_clock_fmax_info] {
        if {[lindex $domain 0] eq "clk"} {
            set fmax [lindex $domain 2]
            if {$fmax > 0} {
                return [expr {1000.0 / $fmax}]
            }
        }
    }
    return ""
}

project_open -revision $project_name $project_name
create_timing_netlist
read_sdc
update_timing_netlist

set regs [all_registers]
set has_regs [expr {[get_collection_size $regs] > 0}]
set out_col [get_port_col $out_port]
set metrics [dict create]

set out_delay ""
set min_cycle ""
if {$has_regs} {
    if {[get_collection_size $out_col] > 0} {
        set out_delay [max_data_delay [get_timing_paths -setup -from $regs -to $out_col -npaths $npaths]]
    }
    set min_cycle [restricted_clock_period]
}
dict set metrics output_timing [fmt_delay $out_delay $decimals]
dict set metrics min_cycle_timing [fmt_delay $min_cycle $decimals]

foreach item [split $in_ports_csv ","] {
    if {$item eq ""} continue
    set kv [split $item ":"]
    set label [lindex $kv 0]
    set pname [lindex $kv 1]
    set in_col [get_port_col $pname]

    set in_delay ""
    set dir_delay ""
    if {[get_collection_size $in_col] > 0} {
        if {$has_regs} {
            set in_delay [max_data_delay [get_timing_paths -setup -from $in_col -to $regs -npaths $npaths]]
        } else {
            if {[get_collection_size $out_col] > 0} {
                set dir_delay [max_data_delay [get_timing_paths -setup -from $in_col -to $out_col -npaths $npaths]]
            }
        }
    }
    dict set metrics "input_timing_${label}" [fmt_delay $in_delay $decimals]
    dict set metrics "direct_path_${label}_to_P" [fmt_delay $dir_delay $decimals]
}

file mkdir [file dirname $metrics_out]
set fp [open $metrics_out w]
dict for {k v} $metrics {
    puts $fp "${k}=${v}"
}
close $fp

delete_timing_netlist
project_close
