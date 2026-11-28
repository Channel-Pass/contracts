use std::{
    fs, io,
    path::{Path, PathBuf},
};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let root = Path::new("proto");
    println!("cargo:rerun-if-changed={}", root.display());

    let mut schemas = Vec::new();
    collect_schemas(root, &mut schemas)?;
    schemas.sort();

    if schemas.is_empty() {
        return Err(io::Error::new(io::ErrorKind::NotFound, "no protobuf contracts found").into());
    }

    let mut config = tonic_prost_build::Config::new();
    config.protoc_executable(protoc_bin_vendored::protoc_bin_path()?);
    config.include_file("channelpass_packages.rs");

    let includes = [root.to_path_buf(), protoc_bin_vendored::include_path()?];
    tonic_prost_build::configure().compile_with_config(config, &schemas, &includes)?;

    Ok(())
}

fn collect_schemas(directory: &Path, schemas: &mut Vec<PathBuf>) -> io::Result<()> {
    for entry in fs::read_dir(directory)? {
        let entry = entry?;
        let path = entry.path();
        let kind = entry.file_type()?;

        if kind.is_dir() {
            collect_schemas(&path, schemas)?;
        } else if kind.is_file() && path.extension().is_some_and(|ext| ext == "proto") {
            schemas.push(path);
        }
    }

    Ok(())
}
